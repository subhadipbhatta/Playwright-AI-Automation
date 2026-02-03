import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Amazon Product Page Object
 * Handles interactions with individual product pages
 */
export class AmazonProductPage extends BasePage {
  // Locators for product details
  private readonly productTitle: Locator;
  private readonly buyButton: Locator;
  private readonly reviewSection: Locator;
  private readonly priceSection: Locator;

  constructor(page: Page) {
    super(page);
    this.productTitle = page.locator('span#productTitle');
    this.buyButton = page.locator('button#add-to-cart-button, button#a-autoid-1-announce');
    this.reviewSection = page.locator('div#reviews-medley-footer');
    this.priceSection = page.locator('span.a-price-whole');
  }

  /**
   * Get product title
   */
  async getProductTitle(): Promise<string> {
    return await this.getText(this.productTitle);
  }

  /**
   * Get unit sales information
   * Note: Amazon doesn't directly display units sold, we extract from available data
   */
  async getUnitsSoldInfo(): Promise<string> {
    try {
      // Look for "Bought in past month" badge
      const boughtBadge = this.page.locator('text=/Bought in past month|Bought in past|Units? sold/i');
      const badge = await boughtBadge.first();
      
      if (badge) {
        const text = await badge.textContent();
        return text?.trim() || 'Information not available';
      }
      
      return 'Information not available on this page';
    } catch (error) {
      return 'Information not available on this page';
    }
  }

  /**
   * Extract units sold from product page or badge
   */
  async extractUnitsSoldFromBadge(): Promise<string> {
    try {
      // Look for common patterns like "X bought in past month"
      const allText = await this.page.locator('body').textContent();
      
      if (!allText) return 'Not available';

      // Look for patterns like "1K bought in past month"
      const match = allText.match(/(\d+(?:[,.]?\d+)?[KMB]?)\s+(?:bought|sold)\s+in\s+past\s+(?:month|30 days)/i);
      if (match) {
        return match[1];
      }

      // Alternative pattern
      const match2 = allText.match(/(\d+(?:[,.]?\d+)?[KMB]?)\s+units?\s+sold/i);
      if (match2) {
        return match2[1];
      }

      return 'Not available';
    } catch (error) {
      return 'Not available';
    }
  }

  /**
   * Go back to previous page
   */
  async goBack(): Promise<void> {
    await this.page.goBack();
    await this.waitForPageLoad();
  }
}
