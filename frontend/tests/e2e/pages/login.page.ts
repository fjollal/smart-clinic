
import { type Page, type Locator } from "@playwright/test";

export class LoginPage {
  readonly page: Page;

  readonly emailInput: Locator;
  readonly passwordInput: Locator;
  readonly signInButton: Locator;
  readonly errorMessage: Locator;
  readonly registerLink: Locator;

  constructor(page: Page) {
    this.page = page;

    this.emailInput = page.getByLabel("Email address");

    this.passwordInput = page.getByLabel("Password", {
      exact: true,
    });

    this.signInButton = page.getByRole("button", {
      name: "Sign in",
      exact: true,
    });

    this.errorMessage = page
      .locator("form")
      .getByRole("alert");

    this.registerLink = page.getByRole("link", {
      name: "Create an account",
    });
  }

  async goto() {
    await this.page.goto("/login");
  }

  async login(email: string, password: string) {
    await this.emailInput.fill(email);
    await this.passwordInput.fill(password);
    await this.signInButton.click();
  }
}
