import { BasePage } from './BasePage.js';

export class AmazonHomePage extends BasePage {
  constructor(page) {
    super(page);
    this.searchBox = page.locator('input#twotabsearchtextbox');
    this.searchButton = page.locator('button[type="submit"], input[type="submit"], .s-searchbar-submit');
  }

  async navigateToAmazon() {
    await this.navigateTo('https://www.amazon.com');
    await this.page.waitForLoadState('domcontentloaded');
    await this.page.waitForTimeout(2000);
  }

  async searchForProduct(productName) {
    try {
      await this.fillText(this.searchBox, productName);
      await this.pressEnter(this.searchBox);
      await this.page.waitForLoadState('networkidle');
    } catch (error) {
      await this.click(this.searchButton);
      await this.page.waitForLoadState('networkidle');
    }
  }
}
