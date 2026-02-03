import { BasePage } from './BasePage.js';

export class AmazonProductPage extends BasePage {
  constructor(page) {
    super(page);
    this.title = page.locator('#productTitle, #title');
    this.price = page.locator('#priceblock_ourprice, #priceblock_dealprice');
  }

  async getTitle() {
    return (await this.getText(this.title)).trim();
  }

  async getPrice() {
    return (await this.getText(this.price)).trim();
  }
}
