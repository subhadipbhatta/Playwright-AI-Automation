import { BasePage } from './BasePage.js';

export class AmazonSearchPage extends BasePage {
  constructor(page) {
    super(page);
    this.results = page.locator('.s-search-results, .s-main-slot');
  }

  async getResultsText() {
    return await this.getAllText(this.results);
  }

  async clickFirstResult() {
    const first = this.results.locator('a').first();
    await this.click(first);
    await this.page.waitForLoadState('networkidle');
  }
}
