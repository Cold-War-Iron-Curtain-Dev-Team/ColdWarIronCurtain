"""Script arithmetic as the game does it, in whole numbers.

Measured on Hearts of Iron IV 1.20.1.0 with engine_probe.py (results in
data/engine_probe_1.20.1.csv; test_fixedpoint.py replays every case):

- A variable is a signed 64-bit count of hundred-thousandths: five decimals,
  of which the game shows at most three.
- A literal, a product and a quotient drop what is left after the fifth
  decimal (toward zero). A product or quotient whose 64-bit intermediate
  leaves the range wraps round; nothing is reported.
- An inline "mod" is the remainder of the two counts, with the sign of the
  left side. modulo_variable is a different operation: whole numbers only,
  and it does nothing to a negative value or with a modulus below one.
- "round" goes to the nearest whole number, halves away from zero.
- Text shows a value cut, not rounded, to the places asked for.
- One loop runs at most LOOP_PASSES times; nested loops each get the full count.

Values here are those counts ("raw"). Use raw() and show() at the edges.
"""

SCALE = 100000
LOOP_PASSES = 1001  # NDefines.NGame.MAX_EFFECT_ITERATION = 1000 lets 1001 passes run.
_WORD = 1 << 64
_HALF = 1 << 63


def wrap(count):
    """Keep a count inside the signed 64-bit range, as the game's integer does."""
    return (count + _HALF) % _WORD - _HALF


def _toward_zero(numerator, denominator):
    quotient = abs(numerator) // abs(denominator)
    return quotient if (numerator < 0) == (denominator < 0) else -quotient


def raw(text, plain=False):
    """The count for a number written in script, e.g. raw("738.285").

    Inside an inline expression a literal is cut after its fifth decimal.
    As the plain operand of a variable effect (plain=True) a literal with more
    than five decimals is misread: all its decimal digits are taken as a number
    of hundred-thousandths, so 1.234567 becomes 3.34567. The builders never
    write more than five decimals; check with decimals_ok().
    """
    text = str(text).strip()
    negative = text.startswith("-")
    whole, _, decimals = text.lstrip("+-").partition(".")
    if plain and len(decimals) > 5:
        part = int(decimals)
    else:
        part = int((decimals + "00000")[:5])
    count = int(whole or "0") * SCALE + part
    return wrap(-count if negative else count)


def decimals_ok(text):
    """True when a literal is safe to write in script: at most five decimals."""
    return len(str(text).strip().partition(".")[2]) <= 5


def show(count, places=3):
    """The text the game prints for [?variable|places].

    The value is cut, never rounded; at most five decimals are shown. The whole
    part is printed through a 32-bit number, so it is wrong from 2,147,483,648
    up although the value itself is intact.
    """
    sign = "-" if count < 0 else ""
    whole, part = divmod(abs(count), SCALE)
    whole = (whole + (1 << 31)) % (1 << 32) - (1 << 31)
    if places <= 0:
        return f"{sign}{whole}"
    return f"{sign}{whole}.{f'{part:05d}'[:min(places, 5)]}"


def add(a, b):
    return wrap(a + b)


def subtract(a, b):
    return wrap(a - b)


def multiply(a, b):
    return _toward_zero(wrap(a * b), SCALE)


def divide(a, b):
    """a / b. Dividing by zero is not meaningful in the game; it raises here."""
    if b == 0:
        raise ZeroDivisionError("the price engine never divides by zero")
    return _toward_zero(wrap(a * SCALE), b)


def mod(a, b):
    """Inline "mod": remainder with the sign of a. A zero modulus leaves a alone."""
    if b == 0:
        return a
    remainder = abs(a) % abs(b)
    return -remainder if a < 0 else remainder


def modulo_variable(a, b):
    """The modulo_variable effect: whole numbers, and no change when it objects."""
    if a < 0 or b < SCALE:
        return a
    return (a // SCALE) % (b // SCALE) * SCALE


def round_whole(a):
    whole = (abs(a) + SCALE // 2) // SCALE * SCALE
    return -whole if a < 0 else whole


def at_least(a, b):
    """Inline "max = b": the larger of the two."""
    return max(a, b)


def at_most(a, b):
    """Inline "min = b": the smaller of the two."""
    return min(a, b)


def clamp(a, low, high):
    return min(max(a, low), high)


def run(start, operations, stored=False):
    """Replay one probe case: a start value and a list of (operation, operands...).

    stored=False is one inline expression; stored=True is separate variable
    effects, which differ in how the remainder is taken and in how a literal
    with more than five decimals is read.
    """
    value = raw(start, plain=stored)
    for name, *operands in operations:
        counts = [raw(operand, plain=stored) for operand in operands]
        if name == "add":
            value = add(value, counts[0])
        elif name == "subtract":
            value = subtract(value, counts[0])
        elif name == "multiply":
            value = multiply(value, counts[0])
        elif name == "divide":
            value = divide(value, counts[0])
        elif name == "mod":
            value = modulo_variable(value, counts[0]) if stored else mod(value, counts[0])
        elif name == "round":
            value = round_whole(value)
        elif name == "max":
            value = at_least(value, counts[0])
        elif name == "min":
            value = at_most(value, counts[0])
        elif name == "clamp":
            value = clamp(value, counts[0], counts[1])
        else:
            raise ValueError(f"unknown operation {name}")
    return value
