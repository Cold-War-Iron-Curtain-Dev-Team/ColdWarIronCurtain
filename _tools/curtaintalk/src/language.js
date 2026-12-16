'use strict';
// Shared by the standalone editor and the command line. Input is data only.
const Language = (() => {
  const palettes = {
    workbench: ['#000022','#0055aa','#ffffff','#ff8800'],
    amber:     ['#160e09','#794011','#ffe2a1','#ffa522'],
    phosphor:  ['#001b18','#126654','#c1ffcd','#42ee8b'],
    mono:      ['#12141b','#595b66','#ffffef','#bcbdb7']
  };
  const colors = ['ink','mid','paper','accent'];
  const destinations = ['quotes','portfolio','history'];
  class Diagnostic extends Error {
    constructor(line, message) {
      super('Line ' + line + ' · ' + message);
      this.name = 'CurtainTalkError';
      this.line = line;
    }
  }
  function compile(source) {
    let line = 1;
    function fail(message, at = line) { throw new Diagnostic(at, message); }
    if (new TextEncoder().encode(source).length > 131072) fail('The source limit is 128 KiB of text.');
    const stack = {version: 1, name: '', width: 310, height: 210, palette: 'workbench',
      layers: [], cards: [], warnings: []};
    const lines = source.replace(/^\uFEFF/, '').split(/\r\n?|\n/);
    const settings = new Set();
    const primitives = ['box','frame','line','text','plot'];
    let card, layer, ended = false, count = 0;
    for (const raw of lines) {
      parseLine(raw);
      line++;
    }
    if (layer) fail('Missing END for layer ' + layer.name, layer.line);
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
        if (type === 'go') { oneOf(['to']); return {type,target:id(),line}; }
        if (type === 'open') return {type,target:oneOf(destinations),line};
        if (type === 'close') return {type,line};
        fail('Expected GO TO, OPEN or CLOSE.');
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
        if (op === 'size') { stack.width=number('Width',120,310); stack.height=number('Height',64,290); }
        if (op === 'palette') stack.palette = oneOf(Object.keys(palettes));
      } else if (op === 'layer') {
        if (card) fail('Define layers before the first card.');
        layer = {name:id(),line,ops:[]};
        if (stack.layers.some(l=>l.name===layer.name)) fail('Duplicate layer ' + layer.name + '.');
        stack.layers.push(layer);
      } else if (op === 'card') {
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
        } else fail('Unknown command "' + op + '".');
        if (instr) card.ops.push(instr);
      }
      done();
    }
  }

  function route(stack, start = stack.cards[0].name) {
    const cards = [];
    let duration = 0, name = start;
    while (name) {
      const card = stack.cards.find(c => c.name === name);
      if (!card || cards.length >= stack.cards.length) throw new Error('Invalid card path.');
      cards.push({card,offset:duration});
      duration += card.duration;
      name = card.next?.type === 'go' ? card.next.target : null;
    }
    return {cards, duration};
  }
  function locate(path, elapsed) {
    const time = Math.min(path.duration,Math.max(0,elapsed));
    let i = path.cards.length-1;
    while (i > 0 && path.cards[i].offset > time) i--;
    const {card,offset} = path.cards[i];
    const ms = time-offset;
    return {card,ms,done:time === path.duration,action:ms===card.duration ? card.next : null};
  }
  return {compile, route, locate, palettes, colors, Diagnostic};
})();
if (typeof module !== 'undefined') module.exports = Language;
