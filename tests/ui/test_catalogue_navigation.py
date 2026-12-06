import re
from urllib.parse import urlsplit

import pytest
from playwright.sync_api import expect

from pages.home_page import HomePage

pytestmark = [pytest.mark.ui, pytest.mark.regression]


def test_price_slider_max_twenty_limits_displayed_prices(page):
    """Goal: filter the catalogue by maximum price using the keyboard.
    Precondition: the catalogue has loaded with its upper handle at 100.
    Expected: the handle reads 20 and every displayed price is at most 20."""
    home = HomePage(page).open()
    expect(home.price_max_slider).to_have_attribute("aria-valuenow", "100")
    names = home.lower_max_price_to_twenty()
    expect(home.price_max_slider).to_have_attribute("aria-valuenow", "20")
    assert names
    expect(home.product_names).to_have_text(names)
    expect(home.product_prices).to_have_count(len(names))
    prices = home.prices()
    assert prices and all(price <= 20 for price in prices), prices


def test_catalogue_next_page_shows_other_products(page):
    """Goal: navigate to the next page of the catalogue.
    Precondition: the first page lists products and a Next control is available.
    Expected: Next displays a nonempty list different from the first page."""
    home = HomePage(page).open()
    expect(home.product_names.first).to_be_visible()
    first_page = {name.strip() for name in home.product_names.all_inner_texts()}
    next_names = home.next_page()
    assert next_names
    expect(home.product_names).to_have_text(next_names)
    assert set(next_names) != first_page


def test_home_controls_show_contact_and_search_labels(page):
    """Goal: verify the spelling of the Contact and Search controls.
    Precondition: the storefront is open.
    Expected: the navigation link reads Contact and the search button reads Search."""
    home = HomePage(page).open()
    expect(home.nav_contact).to_have_text("Contact")
    expect(home.search_button).to_have_text("Search")


def test_footer_github_link_opens_repository_in_new_tab(page):
    """Goal: open the Toolshop repository from the storefront footer.
    Precondition: the storefront is open in its own tab.
    Expected: a new tab reaches the Toolshop repository and the original keeps the catalogue."""
    home = HomePage(page).open()
    storefront_url = page.url
    github_tab = home.open_footer_github()
    expect(github_tab).to_have_url(re.compile(r"/testsmith-io/practice-software-testing/?$"))
    assert urlsplit(github_tab.url).hostname == "github.com"
    expect(page).to_have_url(storefront_url)
    expect(home.product_names.first).to_be_visible()
    github_tab.close()
