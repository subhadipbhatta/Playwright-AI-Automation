/**
 * Report Generator Utility
 * Generates formatted reports for test results
 */
export class ReportGenerator {
  private reportContent: string = '';

  /**
   * Add a section header
   */
  addHeader(title: string, level: number = 1): this {
    const hashmarks = '#'.repeat(level);
    this.reportContent += `\n${hashmarks} ${title}\n\n`;
    return this;
  }

  /**
   * Add a paragraph
   */
  addParagraph(text: string): this {
    this.reportContent += `${text}\n\n`;
    return this;
  }

  /**
   * Add a table
   */
  addTable(headers: string[], rows: any[][]): this {
    // Calculate column widths
    const colWidths = headers.map((header, idx) => {
      const headerLen = header.length;
      const maxRowLen = Math.max(
        ...rows.map(row => String(row[idx] || '').length)
      );
      return Math.max(headerLen, maxRowLen) + 2;
    });

    // Create header row
    this.reportContent += '| ' + headers.map((h, i) => h.padEnd(colWidths[i])).join('| ') + '|\n';
    
    // Create separator
    this.reportContent += '|' + colWidths.map(w => '-'.repeat(w + 1)).join('|') + '|\n';

    // Create data rows
    rows.forEach(row => {
      this.reportContent += '| ' + row.map((cell, i) => String(cell || '').padEnd(colWidths[i])).join('| ') + '|\n';
    });

    this.reportContent += '\n';
    return this;
  }

  /**
   * Add a list
   */
  addList(items: string[], ordered: boolean = false): this {
    items.forEach((item, index) => {
      const prefix = ordered ? `${index + 1}.` : '-';
      this.reportContent += `${prefix} ${item}\n`;
    });
    this.reportContent += '\n';
    return this;
  }

  /**
   * Add bold text
   */
  addBold(text: string): this {
    this.reportContent += `**${text}**\n\n`;
    return this;
  }

  /**
   * Add code block
   */
  addCodeBlock(code: string, language: string = ''): this {
    this.reportContent += `\`\`\`${language}\n${code}\n\`\`\`\n\n`;
    return this;
  }

  /**
   * Get the complete report
   */
  getReport(): string {
    return this.reportContent;
  }

  /**
   * Clear the report
   */
  clear(): this {
    this.reportContent = '';
    return this;
  }
}
