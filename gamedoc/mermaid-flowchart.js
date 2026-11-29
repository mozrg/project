'use strict';

function readFlowchartNode(source, line) {
  const id = source.match(/^[\p{L}\p{N}_]+/u)?.[0];
  if (!id) throw new SyntaxError(`Строка ${line}: ожидается имя узла.`);

  let rest = source.slice(id.length).trimStart();
  const shape = { '[': ']', '{': '}', '(': ')' }[rest[0]];
  if (!shape) return { id, rest };

  const kind = rest[0] === '{' ? 'condition' : rest[0] === '(' ? 'event' : undefined;
  rest = rest.slice(1).trimStart();
  let label;
  if (rest.startsWith('"')) {
    const quoted = rest.match(/^"((?:\\.|[^"\\])*)"/);
    if (!quoted) throw new SyntaxError(`Строка ${line}: закройте кавычки в тексте узла.`);
    label = quoted[1].replace(/\\(["\\])/g, '$1');
    rest = rest.slice(quoted[0].length).trimStart();
  } else {
    const closingIndex = rest.indexOf(shape);
    if (closingIndex < 0) throw new SyntaxError(`Строка ${line}: закройте скобку узла.`);
    label = rest.slice(0, closingIndex);
    rest = rest.slice(closingIndex);
  }
  if (!rest.startsWith(shape)) throw new SyntaxError(`Строка ${line}: ожидается ${shape} после текста узла.`);

  return { id, text: label.trim() || id, kind, rest: rest.slice(1).trimStart() };
}

function positionFlowchart(nodes, edges, direction) {
  const linked = new Set(edges.map(edge => edge.to));
  const outgoing = new Map(nodes.map(node => [node.id, []]));
  for (const edge of edges) outgoing.get(edge.from).push(edge.to);

  // Keep loop arrows in the graph and omit them when calculating the layout.
  const visiting = new Set();
  const visited = new Set();
  const cycleLinks = new Map();
  const ordered = [];
  function visit(id) {
    if (visited.has(id)) return;
    visiting.add(id);
    for (const target of outgoing.get(id)) {
      if (visiting.has(target)) {
        if (!cycleLinks.has(id)) cycleLinks.set(id, new Set());
        cycleLinks.get(id).add(target);
      } else {
        visit(target);
      }
    }
    visiting.delete(id);
    visited.add(id);
    ordered.push(id);
  }
  for (const node of nodes) if (!linked.has(node.id)) visit(node.id);
  for (const node of nodes) visit(node.id);

  const rank = new Map(nodes.map(node => [node.id, 0]));
  for (const id of ordered.reverse()) {
    for (const target of outgoing.get(id)) {
      if (!cycleLinks.get(id)?.has(target)) {
        rank.set(target, Math.max(rank.get(target), rank.get(id) + 1));
      }
    }
  }

  const rows = [];
  const horizontal = direction === 'LR' || direction === 'RL';
  const reverse = direction === 'RL' || direction === 'BT';
  for (const node of nodes) {
    const index = rank.get(node.id);
    (rows[index] ??= []).push(node);
    node.kind ??= linked.has(node.id) ? 'action' : 'event';
  }
  if (reverse) rows.reverse();
  const maxWidth = Math.max(...rows.map(row => row.length));
  const longestLabel = Math.max(...nodes.map(node => node.text.length));
  const rowStep = Math.max(110, 44 + Math.ceil(longestLabel / 20) * 19);

  rows.forEach((row, depth) => {
    row.forEach((node, column) => {
      const center = column + (maxWidth - row.length) / 2;
      node.x = Math.round((horizontal ? depth : center) * 224);
      node.y = Math.round((horizontal ? center : depth) * rowStep);
    });
  });
}

function parseMermaidFlowchart(source) {
  if (source.length > 75_000) throw new SyntaxError('Схема слишком большая для вставки.');
  const text = source.trim();
  const fenced = text.match(/^```(?:mermaid)?[\t ]*\r?\n([\s\S]*?)\r?\n[\t ]*```$/i);
  const lines = (fenced ? fenced[1] : text).split(/\r?\n/)
    .map((line, index) => ({ text: line.trim(), number: index + 1 }))
    .filter(line => line.text && !line.text.startsWith('%%'));
  const header = lines.shift()?.text.match(/^(?:flowchart|graph)\s+(TD|TB|BT|LR|RL)\s*;?$/i);
  if (!header) throw new SyntaxError('Вставьте блок Mermaid, который начинается с flowchart TD или graph TD.');

  const nodes = new Map();
  const edges = [];
  function remember(node) {
    if (nodes.has(node.id) && node.text === undefined) return;
    nodes.set(node.id, { id: node.id, text: node.text ?? node.id, kind: node.kind });
  }
  for (const line of lines) {
    let from = readFlowchartNode(line.text, line.number);
    remember(from);
    while (from.rest.startsWith('-->')) {
      const target = from.rest.slice(3).trimStart();
      const label = target.match(/^\|([^|]*)\|\s*/);
      const to = readFlowchartNode(label ? target.slice(label[0].length) : target, line.number);
      remember(to);
      edges.push({ from: from.id, to: to.id, label: label?.[1].trim() ?? '' });
      from = to;
      if (edges.length > 400) throw new SyntaxError('Схема должна содержать до 400 стрелок.');
    }
    if (from.rest && from.rest !== ';') {
      throw new SyntaxError(`Строка ${line.number}: используйте узлы и стрелки --> с подписью |текст|.`);
    }
    if (nodes.size > 200) throw new SyntaxError('Схема должна содержать до 200 узлов.');
  }
  if (!nodes.size) throw new SyntaxError('Добавьте хотя бы один узел после заголовка схемы.');

  const list = [...nodes.values()];
  positionFlowchart(list, edges, header[1].toUpperCase());
  return { nodes: list, edges };
}

if (typeof module !== 'undefined' && module.exports) module.exports = parseMermaidFlowchart;
