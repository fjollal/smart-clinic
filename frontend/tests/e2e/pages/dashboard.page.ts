
import { type Page, type Locator } from "@playwright/test";

export class DashboardPage {
  readonly page: Page;
  readonly logoutButton: Locator;

  constructor(page: Page) {
    this.page = page;

    this.logoutButton = page.getByRole("button", {
      name: "Logout",
      exact: true,
    });
  }

  getHeading(role: string) {
    const roleName =
      role.charAt(0).toUpperCase() + role.slice(1);

    return this.page.getByRole("heading", {
      name: `${roleName} Dashboard`,
      exact: true,
    });
  }

  getUserEmail(email: string) {
    return this.page.getByText(email, {
      exact: true,
    });
  }

  async logout() {
    await this.logoutButton.click();
  }
}
