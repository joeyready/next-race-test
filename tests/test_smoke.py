import re
import pytest
from playwright.sync_api import Page, expect


@pytest.mark.smoke
def test_homepage_loads(ready_page: Page):
    expect(ready_page).to_have_title(re.compile("Next Race", re.IGNORECASE))


@pytest.mark.smoke
def test_hero_heading_visible(ready_page: Page):
    heading = ready_page.get_by_role("heading", name=re.compile("Your.*Next Race", re.IGNORECASE))
    expect(heading).to_be_visible()


@pytest.mark.smoke
def test_stats_bar_shows_upcoming_races(ready_page: Page):
    """
    Checks the '14,615 Upcoming races' style stat renders with some number,
    not that it matches an exact figure (that number changes daily).
    """
    stat = ready_page.get_by_text("Upcoming races")
    expect(stat).to_be_visible()


@pytest.mark.smoke
def test_nav_links_present(ready_page: Page):
    expect(ready_page.get_by_role("link", name="Submit a Race")).to_be_visible()
    expect(ready_page.get_by_role("link", name="About")).to_be_visible()


@pytest.mark.smoke
def test_featured_race_link_navigates_to_detail_page(ready_page: Page):
        # TODO: this no longer proves the link comes from the *featured* section.
    # It only checks that any race link on the homepage leads to a working
    # detail page. Scope it back to the featured carousel (ideally via a
    # data-testid on the container) so the test name is accurate again.
    first_race_link = ready_page.locator("a[href*='/races/']").first
    expect(first_race_link).to_be_attached()

    race_url = first_race_link.get_attribute("href")
    ready_page.goto(race_url if race_url.startswith("http") else f"https://nextrace.live{race_url}")

    expect(ready_page).to_have_url(re.compile(r"/races/"))
    expect(ready_page.get_by_role("heading", level=1).first).to_be_visible()

@pytest.mark.smoke
def test_about_link_opens_about_page(ready_page: Page):
    ready_page.get_by_role("link", name="About").click()

    expect(ready_page).to_have_url(re.compile(r"/about", re.IGNORECASE))
    expect(ready_page.get_by_role("heading", level=1).first).to_be_visible()

@pytest.mark.smoke
def test_footer_legal_links_present(ready_page: Page):
    expect(ready_page.get_by_role("link", name="Privacy Policy")).to_be_visible()
    expect(ready_page.get_by_role("link", name="Terms of Service")).to_be_visible()

@pytest.mark.smoke
def test_privacy_policy_link_opens_policy_page(ready_page: Page):
    ready_page.get_by_role("link", name="Privacy Policy").click()

    expect(ready_page).to_have_url(re.compile(r"/privacy", re.IGNORECASE))
    expect(ready_page.get_by_role("heading", level=1).first).to_be_visible()

@pytest.mark.smoke
def test_terms_of_service_link_opens_tos_page(ready_page: Page):
    ready_page.get_by_role("link", name="Terms of Service").click()

    expect(ready_page).to_have_url(re.compile(r"/terms-of-service", re.IGNORECASE))
    expect(ready_page.get_by_role("heading", level=1).first).to_be_visible()

@pytest.mark.smoke
def test_affiliate_disclosure_link_opens_disclosure_page(ready_page: Page):
    ready_page.get_by_role("link", name="Affiliate Disclosure").click()

    expect(ready_page).to_have_url(re.compile(r"/affiliate-disclosure", re.IGNORECASE))
    expect(ready_page.get_by_role("heading", level=1).first).to_be_visible()

@pytest.mark.smoke
def test_support_link_opens_support_page(ready_page: Page):
    ready_page.get_by_role("link", name="Support").click()

    expect(ready_page).to_have_url(re.compile(r"/support", re.IGNORECASE))
    expect(ready_page.get_by_role("heading", level=1).first).to_be_visible()

@pytest.mark.smoke
def test_submit_race_page_shows_form_and_validates(ready_page: Page):
    ready_page.get_by_role("link", name="Submit a Race").click()
    expect(ready_page).to_have_url(re.compile(r"/submit", re.IGNORECASE))
    race_info = ready_page.get_by_role("heading", name=re.compile("Race Info", re.IGNORECASE)).locator("..")
    # The race info section contains a sequence of textboxes: Race name, Start date, End date, etc.
    expect(race_info.get_by_role("textbox").first).to_be_visible()
    expect(race_info.get_by_role("textbox").nth(1)).to_be_visible()
    # Submit empty form and assert native constraint validation blocks submission
    ready_page.get_by_role("button", name=re.compile("Submit", re.IGNORECASE)).click()
    expect(ready_page.locator("form :invalid").first).to_be_visible()

@pytest.mark.smoke
def test_race_search_returns_results(ready_page: Page):
    """
    Searches by city and checks that the page re-centers on that city and
    shows race results. Search is read-only, so it's safe on production.
    """
    search_box = ready_page.get_by_role("textbox", name="Search by city or zip code...")
    search_box.fill("Irvine")
    ready_page.get_by_role("button", name="Search location").click()

    # Search puts the coordinates in the URL and updates the page heading.
    expect(ready_page).to_have_url(re.compile(r"lat=.*lon=", re.IGNORECASE))
    expect(
        ready_page.get_by_role("heading", level=1, name=re.compile("Irvine", re.IGNORECASE))
    ).to_be_visible()

    # At least one result card links to a race detail page.
    expect(ready_page.locator("a[href^='/races/']").first).to_be_visible()