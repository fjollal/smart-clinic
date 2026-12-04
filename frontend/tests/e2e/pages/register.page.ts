
import { type Page, type Locator } from "@playwright/test";

interface RegistrationData {
  firstName: string;
  lastName: string;
  email: string;
  password: string;
  confirmPassword?: string;
}

export class RegisterPage {
  readonly page: Page;

  readonly firstNameInput: Locator;
  readonly lastNameInput: Locator;
  readonly emailInput: Locator;
  readonly passwordInput: Locator;
  readonly confirmPasswordInput: Locator;
  readonly createAccountButton: Locator;
  readonly errorMessage: Locator;

  constructor(page: Page) {
    this.page = page;

    this.firstNameInput = page.getByLabel("First name");

    this.lastNameInput = page.getByLabel("Last name");

    this.emailInput = page.getByLabel("Email address");

    this.passwordInput = page.getByLabel("Password", {
      exact: true,
    });

    this.confirmPasswordInput = page.getByLabel(
      "Confirm password",
      { exact: true }
    );

    this.createAccountButton = page.getByRole("button", {
      name: "Create account",
      exact: true,
    });

    this.errorMessage = page
      .locator("form")
      .getByRole("alert");
  }

  async goto() {
    await this.page.goto("/register");
  }

  async register(data: RegistrationData) {
    await this.firstNameInput.fill(data.firstName);
    await this.lastNameInput.fill(data.lastName);
    await this.emailInput.fill(data.email);
    await this.passwordInput.fill(data.password);

    await this.confirmPasswordInput.fill(
      data.confirmPassword ?? data.password
    );

    await this.createAccountButton.click();
  }
}
