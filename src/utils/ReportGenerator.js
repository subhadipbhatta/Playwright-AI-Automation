export function generateReport(data) {
  // simple markdown generator stub
  let md = '# Report\n\n';
  for (const item of data) {
    md += `- ${item}\n`;
  }
  return md;
}
