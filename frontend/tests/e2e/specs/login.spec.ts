
import { test, expect } from "../fixtures/auth.fixture";
import { users } from "../data/users";

test.describe("Authentication - Login", () => {
  test.beforeAll(async ({ playwright }) => {
    const request = await playwright.request.newContext({
      baseURL:
        process.env.E2E_BASE_URL || "http://127.0.0.1:3100",
    });
    const patient = users.patient;

    try {
      const loginResponse = await request.post(
        "/backend/auth/login",
        {
          data: {
            email: patient.email,
            password: patient.password,
          },
        }
      );

      if (loginResponse.ok()) {
        return;
      }

      if (loginResponse.status() !== 401) {
        throw new Error(
          `Could not verify the E2E patient account (HTTP ${loginResponse.status()}).`
        );
      }

      const registrationResponse = await request.post(
        "/backend/auth/register",
        {
          data: {
            first_name: "E2E",
            last_name: "Patient",
            email: patient.email,
            password: patient.password,
          },
        }
      );

      if (
        !registrationResponse.ok() &&
        registrationResponse.status() !== 409
      ) {
        throw new Error(
          `Could not prepare the E2E patient account (HTTP ${registrationResponse.status()}).`
        );
      }

      const verificationResponse = await request.post(
        "/backend/auth/login",
        {
          data: {
            email: patient.email,
            password: patient.password,
          },
        }
      );

      if (!verificationResponse.ok()) {
        throw new Error(
          "The E2E patient account exists but its credentials are invalid."
        );
      }
    } finally {
      await request.dispose();
    }
  });

  test.beforeEach(async ({ loginPage }) => {
    await loginPage.goto();
  });

  for (const role of ["patient", "doctor", "admin"] as const) {
    test(`should successfully login as ${role}`, async ({
      page,
      loginPage,
      dashboardPage,
    }) => {
      const user = users[role];

      await test.step("Enter valid credentials", async () => {
        await loginPage.login(user.email, user.password);
      });

      await test.step("Verify dashboard redirect", async () => {
        await expect(page).toHaveURL(
          new RegExp(`${user.dashboard}$`)
        );
      });

      await test.step("Verify dashboard content", async () => {
        await expect(
          dashboardPage.getHeading(role)
        ).toBeVisible();

        await expect(
          dashboardPage.getUserEmail(user.email)
        ).toBeVisible();
      });
    });
  }

  test("should reject invalid credentials", async ({
    page,
    loginPage,
  }) => {
    await loginPage.login(
      users.patient.email,
      "IncorrectPassword123!"
    );

    await expect(loginPage.errorMessage).toContainText(
      "Invalid email or password"
    );

    await expect(page).toHaveURL(/\/login$/);
  });

  test("should validate empty required fields", async ({
    page,
    loginPage,
  }) => {
    await loginPage.signInButton.click();

    await expect(
      page.getByText("Please enter a valid email address", {
        exact: true,
      })
    ).toBeVisible();

    await expect(
      page.getByText("Password is required", {
        exact: true,
      })
    ).toBeVisible();

    await expect(page).toHaveURL(/\/login$/);
  });
});
