/**
 * Data Extractor Utility
 * Handles data extraction and transformation
 */
export class DataExtractor {
  /**
   * Parse units sold from string
   * Converts "1K" to "1000", "2.5M" to "2500000", etc.
   */
  static parseUnitsSold(text: string): number {
    const match = text.match(/(\d+(?:\.\d+)?)\s*([KMB]?)/);
    
    if (!match) return 0;

    let value = parseFloat(match[1]);
    const multiplier = match[2];

    switch (multiplier.toUpperCase()) {
      case 'K':
        value *= 1000;
        break;
      case 'M':
        value *= 1000000;
        break;
      case 'B':
        value *= 1000000000;
        break;
    }

    return Math.floor(value);
  }

  /**
   * Format units for display
   */
  static formatUnits(units: number): string {
    if (units >= 1000000) {
      return (units / 1000000).toFixed(1) + 'M';
    } else if (units >= 1000) {
      return (units / 1000).toFixed(1) + 'K';
    }
    return units.toString();
  }

  /**
   * Extract brand from product name
   */
  static extractBrand(productName: string): string {
    // Remove common suffixes and get first meaningful word
    const cleaned = productName
      .replace(/[\(\)\[\]]/g, ' ')
      .split(/[\s\-,]/)[0]
      .trim();
    
    return cleaned || 'Unknown';
  }

  /**
   * Create a table string from data
   */
  static createTable(headers: string[], rows: any[][]): string {
    // Calculate column widths
    const colWidths = headers.map((header, idx) => {
      const headerLen = header.length;
      const maxRowLen = Math.max(
        ...rows.map(row => String(row[idx] || '').length)
      );
      return Math.max(headerLen, maxRowLen) + 2;
    });

    // Create header row
    let table = '| ' + headers.map((h, i) => h.padEnd(colWidths[i])).join('| ') + '|\n';
    
    // Create separator
    table += '|' + colWidths.map(w => '-'.repeat(w + 1)).join('|') + '|\n';

    // Create data rows
    rows.forEach(row => {
      table += '| ' + row.map((cell, i) => String(cell || '').padEnd(colWidths[i])).join('| ') + '|\n';
    });

    return table;
  }
}
