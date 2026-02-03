import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Amazon Home Page Object
 * Handles interactions with Amazon's home page
 */
export class AmazonHomePage extends BasePage {
  // Locators
  private readonly searchBox: Locator;
  private readonly searchButton: Locator;

  constructor(page: Page) {
    super(page);
    this.searchBox = page.locator('input#twotabsearchtextbox');
    // Try multiple selector variations for search button
    this.searchButton = page.locator('button[type="submit"], input[type="submit"], .s-searchbar-submit');
  }

  /**
   * Navigate to Amazon home page
   */
  async navigateToAmazon(): Promise<void> {
    await this.navigateTo('https://www.amazon.com');
    // Wait longer for Amazon to fully load
    await this.page.waitForLoadState('domcontentloaded');
    await this.page.waitForTimeout(2000);
  }

  /**
   * Search for a product
   */
  async searchForProduct(productName: string): Promise<void> {
    try {
      await this.fillText(this.searchBox, productName);
      // Try pressing Enter instead of clicking button
      await this.pressEnter(this.searchBox);
      await this.page.waitForLoadState('networkidle');
    } catch (error) {
      // Fallback: try clicking the button
      await this.click(this.searchButton);
      await this.page.waitForLoadState('networkidle');
    }
  }
}
