export interface ParsedTable {
  columns: string[];
  rows: string[][];
}

const SEPARATOR = " | ";

/**
 * Parses the "col | col\n----\nval | val" shape produced by
 * orchestrator.py's _format(). Returns null if the content doesn't match
 * (e.g. "(no rows)", error text, or free-form messages).
 */
export function parseTable(content: string): ParsedTable | null {
  const lines = content.split("\n");
  if (lines.length < 2) return null;
  if (!/^-+$/.test(lines[1])) return null;

  const columns = lines[0].split(SEPARATOR);
  if (columns.length < 2) return null;

  const rows = lines
    .slice(2)
    .map((line) => line.split(SEPARATOR).map(formatCell));
  if (rows.some((row) => row.length !== columns.length)) return null;

  return { columns, rows };
}

const FLOAT = /^-?\d+\.\d+$/;

function formatCell(cell: string): string {
  return FLOAT.test(cell) ? Number(cell).toFixed(1) : cell;
}
