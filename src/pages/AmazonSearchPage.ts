import { Page, Locator } from '@playwright/test';
import { BasePage } from './BasePage';

/**
 * Amazon Search Results Page Object
 * Handles interactions with search results page
 */
export class AmazonSearchPage extends BasePage {
  // Locators for search results
  private readonly productItems: Locator;
  private readonly productBrands: Locator;
  private readonly productRatings: Locator;
  private readonly priceFilter: Locator;

  constructor(page: Page) {
    super(page);
    this.productItems = page.locator('div[data-component-type="s-search-result"]');
    this.productBrands = page.locator('span.a-size-base-plus.a-color-base.a-text-normal');
    this.productRatings = page.locator('span.a-icon-star-small span.a-icon-star');
  }

  /**
   * Get top 3 product results
   */
  async getTopThreeResults(): Promise<Array<{ title: string; brand: string; url: string }>> {
    await this.waitForPageLoad();
    
    const results: Array<{ title: string; brand: string; url: string }> = [];
    const items = await this.productItems.all();

    for (let i = 0; i < Math.min(3, items.length); i++) {
      const item = items[i];
      const titleLocator = item.locator('h2 a span');
      const linkLocator = item.locator('h2 a');

      const title = await titleLocator.textContent() ?? '';
      const url = await linkLocator.getAttribute('href') ?? '';

      // Extract brand from title (first few words usually contain brand)
      const brand = this.extractBrand(title);

      results.push({
        title: title.trim(),
        brand: brand,
        url: url
      });
    }

    return results;
  }

  /**
   * Extract brand name from product title
   */
  private extractBrand(title: string): string {
    // Extract the first part before common separators
    const parts = title.split(/[\s\-,]/);
    return parts[0]?.trim() || 'Unknown';
  }

  /**
   * Search for a specific brand in top 3 results
   */
  async isBrandInTopThree(brandName: string): Promise<boolean> {
    const topThree = await this.getTopThreeResults();
    return topThree.some(result => 
      result.brand.toLowerCase().includes(brandName.toLowerCase()) ||
      result.title.toLowerCase().includes(brandName.toLowerCase())
    );
  }

  /**
   * Click on a product to view details
   */
  async clickProductByIndex(index: number): Promise<void> {
    const items = await this.productItems.all();
    if (index < items.length) {
      const titleLink = items[index].locator('h2 a');
      await this.click(titleLink);
      await this.waitForPageLoad();
    }
  }

  /**
   * Get all product titles from search results
   */
  async getAllProductTitles(): Promise<string[]> {
    await this.waitForPageLoad();
    const items = await this.productItems.all();
    const titles: string[] = [];

    for (const item of items) {
      const titleLocator = item.locator('h2 a span');
      const title = await titleLocator.textContent();
      if (title) {
        titles.push(title.trim());
      }
    }

    return titles;
  }

  /**
   * Get product details for top 3 results with enhanced information
   */
  async getTopThreeResultsWithDetails(): Promise<Array<{ 
    title: string; 
    brand: string; 
    url: string;
    position: number;
  }>> {
    const results = await this.getTopThreeResults();
    return results.map((result, index) => ({
      ...result,
      position: index + 1
    }));
  }
}
