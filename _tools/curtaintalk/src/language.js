'use strict';
// Shared by the standalone editor and the command line. Input is data only.
const Language = (() => {
  const palettes = {
    platinum:['#14151a','#a4a5aa','#fdfdfb','#414e94'],
    workbench: ['#000022','#0055aa','#ffffff','#ff8800'],
    amber:     ['#160e09','#794011','#ffe2a1','#ffa522'],
    phosphor:  ['#001b18','#126654','#c1ffcd','#42ee8b'],
    mono:      ['#12141b','#595b66','#ffffef','#bcbdb7'],
    workbench2:['#000000','#aaaaaa','#ffffff','#6688bb']
  };
  const colors = ['ink','mid','paper','accent'];
  const destinations = ['quotes','portfolio','history'];
  // What a host can show on a card as it stands at that moment: texts and series.
  const sources = ['date','treasury','issues','weeks','asset','quote'];
  const series = ['selected'];
  // Visual effects, HyperCard's names. Each word list is what must follow the first word.
  const effects = {dissolve:[], checkerboard:[], venetian:[['blinds']], wipe:[['left','right','up','down']],
    iris:[['open','close']], barn:[['door'],['open','close']]};
  class Diagnostic extends Error {
    constructor(line, message) {
      super('Line ' + line + ' · ' + message);
      this.name = 'CurtainTalkError';
      this.line = line;
    }
  }
  function compile(source) {
    const parser=typeof module==='undefined'?Program:require('./program');
    return parser.extended.test(source)?parser.compile(source,Language):legacy(source);
  }
  function legacy(source) {
    let line = 1;
    function fail(message, at = line) { throw new Diagnostic(at, message); }
    if (new TextEncoder().encode(source).length > 131072) fail('The source limit is 128 KiB of text.');
    const stack = {version: 1, name: '', width: 310, height: 210, palette: 'workbench',
      layers: [], cards: [], warnings: []};
    const lines = source.replace(/^\uFEFF/, '').split(/\r\n?|\n/);
    const settings = new Set();
    const primitives = ['box','frame','line','text','plot'];
    let card, layer, ended = false, count = 0, queued = null;
    for (const raw of lines) {
      parseLine(raw);
      line++;
    }
    if (layer) fail('Missing END for layer ' + layer.name, layer.line);
    if (queued) fail('VISUAL needs a BUTTON or an exit after it.', queued.line);
    if (!stack.cards.length) fail('Add a CARD after STACK.', 1);
    const find = name => stack.cards.find(c => c.name === name);
    // Resolve forward references. Only automatic edges must be acyclic.
    for (const c of stack.cards) {
      for (const act of [c.next, ...c.buttons.map(b => b.action)]) {
        if (act?.type === 'go' && !find(act.target)) fail('Unknown card "' + act.target + '".', act.line);
      }
    }
    for (const c of stack.cards) {
      let path = new Set(), n = c;
      while (n.next?.type === 'go') {
        if (path.has(n)) fail('Automatic loop through ' + n.name + '. Use a button to go back.', n.next.line);
        path.add(n);
        n = find(n.next.target);
      }
      if (c.lives && !c.buttons.length)
        fail('LIVE values belong on a card that waits. Give ' + c.name + ' a button.', c.lives[0].line);
      const lastFade = c.ops.filter(d => d.op === 'fade').at(-1);
      if (lastFade?.direction === 'out' && !c.next)
        fail('A fade out needs a destination, or a fade in.', lastFade.line);
    }
    const seen = new Set();
    function visit(c) {
      if (seen.has(c)) return;
      seen.add(c);
      for (const a of [c.next, ...c.buttons.map(b => b.action)]) if (a?.type === 'go') visit(find(a.target));
    }
    visit(stack.cards[0]);
    for (const c of stack.cards) if (!seen.has(c)) stack.warnings.push({line:c.line, message:'Unreachable card ' + c.name});
    return stack;

    function parseLine(raw) {
      // Keep comments outside quoted text. Only quote and backslash can be escaped.
      const tokens = [];
      let pos = 0;
      while (pos < raw.length) {
        if (/\s/.test(raw[pos])) { pos++; continue; }
        if (raw[pos] === '#') break;
        const quoted = raw[pos] === '"';
        let value = '';
        if (quoted) {
          pos++;
          while (pos < raw.length && raw[pos] !== '"') {
            if (raw[pos] === '\\') {
              pos++;
              if (!['"','\\'].includes(raw[pos])) fail('Only double quotes and backslashes can be escaped.');
            }
            value += raw[pos++];
          }
          if (raw[pos++] !== '"') fail('Unclosed string.');
          if (pos < raw.length && !/[\s#]/.test(raw[pos])) fail('Expected a space after the string.');
        } else {
          while (pos < raw.length && !/[\s#]/.test(raw[pos])) value += raw[pos++];
          value = value.toLowerCase();
        }
        tokens.push({quoted, value});
      }
      if (!tokens.length) return;
      if (++count > 1500) fail('A stack can contain up to 1500 instructions.');
      function take(label, quoted = false) {
        const t = tokens.shift();
        if (!t || t.quoted !== quoted) fail('Expected ' + label + '.');
        return t.value;
      }
      function done() { if (tokens.length) fail('Unexpected argument "' + tokens[0].value + '".'); }
      function id() {
        const v = take('a name');
        if (!/^[a-z][a-z0-9_]{0,31}$/.test(v)) fail('Names start with a letter and allow 1–32 letters, digits or underscores.');
        return v;
      }
      function oneOf(options) {
        const v = take(options.join(' / '));
        if (!options.includes(v)) fail('Expected ' + options.join(' / ') + ', got "' + v + '".');
        return v;
      }
      function number(label, lo, hi) {
        const v = take(label);
        if (!/^\d+$/.test(v) || +v < lo || +v > hi) fail(label + ' must be an integer from ' + lo + ' to ' + hi + '.');
        return +v;
      }
      function string() {
        const v = take('text in double quotes', true);
        if (!/^[ -~]+$/.test(v)) fail('Use printable ASCII for the bitmap font.');
        return v;
      }
      const color = () => colors.indexOf(oneOf(colors));
      const point = () => ({x:number('X',0,stack.width-1),y:number('Y',0,stack.height-1)});
      function rect(minW=1, minH=1) {
        const {x,y} = point();
        const w = number('Width',minW,stack.width), h = number('Height',minH,stack.height);
        if (x+w > stack.width || y+h > stack.height) fail('Rectangle exceeds the card bounds.');
        return {x,y,w,h};
      }
      function action(type) {
        let a;
        if (type === 'go') { oneOf(['to']); a = {type,target:id(),line}; }
        else if (type === 'open') a = {type,target:oneOf(destinations),line};
        else if (type === 'close') a = {type,line};
        else fail('Expected GO TO, OPEN or CLOSE.');
        // A waiting VISUAL belongs to the first action after it.
        if (queued) {
          if (type === 'open') fail('VISUAL works with GO TO and CLOSE. OPEN hands over to the host at once.', queued.line);
          a.visual = queued;
          queued = null;
        }
        return a;
      }
      function visual() {
        const words = [oneOf(Object.keys(effects))];
        for (const options of effects[words[0]]) words.push(oneOf(options));
        const ms = number('Milliseconds',1,10000);
        let steps = 16;
        if (tokens.length) {
          steps = number('Steps',1,24);
          if (ms % steps) fail('VISUAL milliseconds must be a multiple of the steps.');
          if (words[0] === 'venetian' && steps > 16) fail('A blind has 16 lines to a slat. Use 16 steps or fewer.');
        } else while (ms % steps) steps--;
        return {effect:words.join(' '),ms,steps,line};
      }
      function draw(op) {
        const d = {op,line};
        if (op === 'line') {
          const a=point(), b=point();
          return {...d,...a,x2:b.x,y2:b.y,color:color()};
        }
        if (op === 'text') {
          const {x,y} = point(), scale=number('Type size',1,4), c=color(), text=string();
          if (x+(text.length*6-1)*scale>stack.width || y+7*scale>stack.height)
            fail('Text exceeds the card bounds. Shorten it or move it.');
          return {...d,x,y,scale,color:c,text};
        }
        Object.assign(d, op === 'plot' ? rect(2,2) : rect(), {color:color()});
        if (op === 'box') d.density = tokens.length ? number('Density',0,16) : 16;
        if (op === 'plot') {
          d.values = [];
          if (tokens.length < 2 || tokens.length > d.w) fail('PLOT needs 2 to ' + d.w + ' values.');
          while (tokens.length) d.values.push(number('Sample',0,100));
        }
        return d;
      }
      function live() {
        const kind = oneOf(['text','plot']), v = {kind,line};
        if (kind === 'text') {
          const {x,y} = point(), scale = number('Type size',1,4), c = color(), source = oneOf(sources);
          const chars = number('Characters',1,48), text = string();
          if (text.length > chars) fail('The sample is longer than the ' + chars + ' characters set aside.');
          if (x+(chars*6-1)*scale>stack.width || y+7*scale>stack.height)
            fail('The live text exceeds the card bounds. Set fewer characters aside or move it.');
          return {...v,x,y,w:(chars*6-1)*scale,h:7*scale,scale,color:c,source,chars,text};
        }
        Object.assign(v, rect(2,2), {color:color(),series:oneOf(series),values:[]});
        if (tokens.length < 2 || tokens.length > Math.min(64,v.w)) fail('LIVE PLOT needs 2 to ' + Math.min(64,v.w) + ' values.');
        while (tokens.length) v.values.push(number('Sample',0,100));
        if (v.w % v.values.length) fail('The width of a LIVE PLOT must be a multiple of its ' + v.values.length + ' values.');
        return v;
      }
      const op = take('a command');
      if (!stack.name && op !== 'stack') fail('Start with STACK followed by a name.');
      if (layer) {
        if (op === 'end') layer = undefined;
        else if (primitives.includes(op)) layer.ops.push(draw(op));
        else fail('Only drawing commands and END are allowed in a layer.');
      } else if (['stack','size','palette'].includes(op)) {
        if (card || stack.layers.length || settings.has(op)) fail('Set ' + op.toUpperCase() + ' once, before layers and cards.');
        settings.add(op);
        if (op === 'stack') stack.name = id();
        if (op === 'size') { stack.width=number('Width',120,310); stack.height=number('Height',64,315); }
        if (op === 'palette') stack.palette = oneOf(Object.keys(palettes));
      } else if (op === 'layer') {
        if (card) fail('Define layers before the first card.');
        layer = {name:id(),line,ops:[]};
        if (stack.layers.some(l=>l.name===layer.name)) fail('Duplicate layer ' + layer.name + '.');
        stack.layers.push(layer);
      } else if (op === 'card') {
        if (queued) fail('VISUAL needs a BUTTON or an exit after it.', queued.line);
        if (stack.cards.length >= 32) fail('A stack can contain up to 32 cards.');
        card = {name:id(),line,duration:0,ops:[],buttons:[],next:null};
        if (stack.cards.some(c=>c.name===card.name)) fail('Duplicate card ' + card.name + '.');
        stack.cards.push(card);
        ended = false;
      } else {
        if (!card) fail('Expected a CARD or LAYER definition.');
        if (ended) fail('The previous action already ended this card.');
        const at = card.duration;
        let instr = {op,line,at};
        if (primitives.includes(op)) Object.assign(instr,draw(op));
        else if (op === 'clear') instr.color = color();
        else if (op === 'show' || op === 'hide') {
          instr.layer = id();
          if (!stack.layers.some(l=>l.name===instr.layer)) fail('Unknown layer ' + instr.layer + '.');
        } else if (op === 'wait' || op === 'fade') {
          if (op === 'fade') instr.direction = oneOf(['in','out']);
          instr.ms = number('Milliseconds',1,60000);
          if (op === 'fade') instr.steps = number('Steps',1,Math.min(16,instr.ms));
          card.duration += instr.ms;
          if (card.duration > 120000) fail('Card duration exceeds two minutes.');
        } else if (op === 'button') {
          if (card.buttons.length >= 16) fail('A card allows up to 16 buttons.');
          const b = {line,at,...rect(10,11),text:string(),action:action(take('a button action'))};
          if (b.text.length*6+4>b.w) fail('Button is too narrow for "' + b.text + '".');
          if (card.buttons.some(o=>b.x<o.x+o.w && o.x<b.x+b.w && b.y<o.y+o.h && o.y<b.y+b.h))
            fail('Button overlaps another button.');
          card.buttons.push(b);
          instr = null;
        } else if (['go','open','close'].includes(op)) {
          if (card.buttons.length) fail('Use either buttons or an automatic exit on a card.');
          card.next = action(op);
          ended = true;
          instr = null;
        } else if (op === 'live') {
          card.lives ??= [];
          if (card.lives.length >= 16) fail('A card allows up to 16 live values.');
          card.lives.push({...live(),at});
          instr = null;
        } else if (op === 'visual') {
          if (queued) fail('A VISUAL is already waiting for a BUTTON or an exit.');
          queued = visual();
          instr = null;
        } else fail('Unknown command "' + op + '".');
        if (instr) card.ops.push(instr);
      }
      done();
    }
  }

  // The way from a card to the next stop. `lead` is a visual effect that brings the first
  // card in, as {from: card, visual}. An effect takes its own time between two cards:
  // an entry with a lead has `begins` (the effect starts) ahead of `offset` (the card's
  // clock starts). A closing effect at the very end is the path's `tail`.
  function route(stack, start = stack.cards[0].name, lead = null) {
    const cards = [];
    let duration = 0, name = start, tail = null;
    while (name) {
      const card = stack.cards.find(c => c.name === name);
      if (!card || cards.length >= stack.cards.length) throw new Error('Invalid card path.');
      if (lead) {
        const begins = duration;
        duration += lead.visual.ms;
        cards.push({card,offset:duration,begins,lead});
      } else cards.push({card,offset:duration});
      duration += card.duration;
      const next = card.next;
      name = next?.type === 'go' ? next.target : null;
      lead = name && next.visual ? {from:card,visual:next.visual} : null;
      if (next?.type === 'close' && next.visual) {
        tail = {from:card,visual:next.visual,offset:duration};
        duration += next.visual.ms;
      }
    }
    return tail ? {cards,duration,tail} : {cards,duration};
  }
  // A button's CLOSE with a visual effect: the card as it stands, then the effect alone.
  function exit(stack, card, action) {
    return {cards:[{card,offset:-card.duration}],duration:action.visual.ms,
      tail:{from:card,visual:action.visual,offset:0},then:action};
  }
  function locate(path, elapsed) {
    const time = Math.min(path.duration,Math.max(0,elapsed));
    const done = time === path.duration;
    if (path.tail && time > path.tail.offset) {
      const {from,visual,offset} = path.tail;
      return {card:from,ms:from.duration,done,action:done ? path.then ?? from.next : null,
        transition:{from,to:null,visual,ms:time-offset}};
    }
    let i = path.cards.length-1;
    while (i > 0 && (path.cards[i].begins ?? path.cards[i].offset) > time) i--;
    const {card,offset,lead} = path.cards[i];
    // During an effect the old card is still the current one, standing at its end.
    if (lead && time < offset) return {card:lead.from,ms:lead.from.duration,done:false,action:null,
      transition:{from:lead.from,to:card,visual:lead.visual,ms:time-(offset-lead.visual.ms)}};
    const ms = time-offset;
    return {card,ms,done,action:ms===card.duration ? card.next : null};
  }
  return {compile, legacy, route, exit, locate, palettes, colors, effects, sources, series, destinations, Diagnostic};
})();
if (typeof module !== 'undefined') module.exports = Language;
