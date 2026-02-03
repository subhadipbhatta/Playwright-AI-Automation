/**
 * Base Page Object Model class (JS)
 */
export class BasePage {
  constructor(page) {
    this.page = page;
  }

  async navigateTo(url) {
    await this.page.goto(url);
  }

  async waitForElement(locator, timeout = 10000) {
    await locator.waitFor({ state: 'visible', timeout });
  }

  async click(locator) {
    await this.waitForElement(locator);
    await locator.click();
  }

  async fillText(locator, text) {
    await this.waitForElement(locator);
    await locator.fill(text);
  }

  async getText(locator) {
    await this.waitForElement(locator);
    return (await locator.textContent()) ?? '';
  }

  async getAllText(locator) {
    const elements = await locator.all();
    const texts = [];
    for (const element of elements) {
      const text = await element.textContent();
      if (text) texts.push(text.trim());
    }
    return texts;
  }

  async waitForNavigation(action) {
    await Promise.all([this.page.waitForLoadState('networkidle'), action()]);
  }

  async pressEnter(locator) {
    await locator.press('Enter');
  }

  async waitForPageLoad() {
    await this.page.waitForLoadState('domcontentloaded');
  }
}
