/**
 * Logger Utility
 * Provides formatted logging for tests
 */
export class Logger {
  private static readonly RESET = '\x1b[0m';
  private static readonly GREEN = '\x1b[32m';
  private static readonly RED = '\x1b[31m';
  private static readonly YELLOW = '\x1b[33m';
  private static readonly BLUE = '\x1b[34m';
  private static readonly CYAN = '\x1b[36m';

  /**
   * Log success message
   */
  static success(message: string): void {
    console.log(`${this.GREEN}✓ ${message}${this.RESET}`);
  }

  /**
   * Log error message
   */
  static error(message: string): void {
    console.log(`${this.RED}✗ ${message}${this.RESET}`);
  }

  /**
   * Log warning message
   */
  static warn(message: string): void {
    console.log(`${this.YELLOW}⚠ ${message}${this.RESET}`);
  }

  /**
   * Log info message
   */
  static info(message: string): void {
    console.log(`${this.BLUE}ℹ ${message}${this.RESET}`);
  }

  /**
   * Log step message
   */
  static step(stepNumber: number, message: string): void {
    console.log(`${this.CYAN}Step ${stepNumber}: ${message}${this.RESET}`);
  }

  /**
   * Log section header
   */
  static header(title: string): void {
    const length = title.length + 4;
    const border = '='.repeat(length);
    console.log(`\n${this.CYAN}${border}${this.RESET}`);
    console.log(`${this.CYAN}= ${title} =${this.RESET}`);
    console.log(`${this.CYAN}${border}${this.RESET}\n`);
  }

  /**
   * Log table
   */
  static table(data: any[]): void {
    console.table(data);
  }
}
