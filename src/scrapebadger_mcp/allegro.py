"""Allegro tool arguments. Path values are single identifiers, never URLs."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, model_validator


class AllegroMarket(BaseModel):
    model_config = ConfigDict(extra="forbid")
    market: Literal["pl", "cz", "sk", "hu"] = Field(
        "pl", description="Storefront. Prices are in PLN, CZK, EUR or HUF respectively."
    )


class AllegroFilters(AllegroMarket):
    page: int = Field(1, ge=1, le=100)
    sort: Literal["relevance", "price_asc", "price_desc", "newest", "popularity"] | None = None
    min_price: str | None = Field(None, pattern=r"^[0-9]{1,12}(\.[0-9]{1,2})?$")
    max_price: str | None = Field(None, pattern=r"^[0-9]{1,12}(\.[0-9]{1,2})?$")


class AllegroSearch(AllegroFilters):
    query: str = Field(min_length=1, max_length=200, description="Keywords or EAN")


class AllegroSuggestionQuery(AllegroMarket):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(min_length=1, max_length=200)


class AllegroOpinionQuery(AllegroMarket):
    model_config = ConfigDict(extra="forbid")
    page: int = Field(1, ge=1, le=100)
    rating: int | None = Field(None, ge=1, le=5)
    sort: Literal["newest", "most_helpful"] | None = None
    feature_id: str | None = Field(None, pattern=r"^[0-9]{1,20}$")
    sentiment: Literal["positive", "negative", "neutral"] | None = None

    @model_validator(mode="after")
    def check_sentiment(self) -> "AllegroOpinionQuery":
        if self.sentiment and not self.feature_id:
            raise ValueError("sentiment requires feature_id")
        return self


class AllegroRatingQuery(AllegroMarket):
    model_config = ConfigDict(extra="forbid")
    page: int = Field(1, ge=1, le=100)
    recommend: bool | None = None


Login = Annotated[str, Field(pattern="^[a-zA-Z0-9_-]{1,250}$")]


class SellerSummary(AllegroMarket):
    model_config = ConfigDict(extra="forbid")
    login: Login


class SellerOffers(AllegroFilters):
    login: Login


class Category(AllegroFilters):
    category: Login


class ProductOffers(AllegroFilters):
    product: Login


class Offer(AllegroMarket):
    offer_id: str = Field(pattern="^[0-9]{5,20}$")


class RepresentativeOffer(AllegroMarket):
    product_id: str = Field(
        pattern="^[a-fA-F0-9]{8}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{4}-[a-fA-F0-9]{12}$"
    )


class ProductReviews(AllegroOpinionQuery, RepresentativeOffer):
    pass


class SellerRatings(AllegroRatingQuery):
    seller_id: str = Field(pattern="^[0-9]{1,20}$")


# Only explicitly mapped SDK methods can be dispatched.
OPERATIONS: dict[str, tuple[str, str, type[BaseModel], str]] = {
    "allegro_search": (
        "/v1/allegro/search",
        "search_offers",
        AllegroSearch,
        "Search by keyword or EAN and compare prices, delivery, ratings and sellers. 5 credits.",
    ),
    "allegro_category": (
        "/v1/allegro/categories/{category}",
        "browse_category",
        Category,
        "List offers using the category slug from an Allegro category URL. 5 credits.",
    ),
    "allegro_seller_offers": (
        "/v1/allegro/sellers/{login}/offers",
        "get_seller_offers",
        SellerOffers,
        "Browse the inventory of a seller by their Allegro login. 5 credits.",
    ),
    "allegro_product_offers": (
        "/v1/allegro/products/{product}/offers",
        "get_product_offers",
        ProductOffers,
        "Compare competing offers using the complete product slug ending in its UUID. 5 credits.",
    ),
    "allegro_offer": (
        "/v1/allegro/offers/{offer_id}",
        "get_offer",
        Offer,
        "Look up a numeric offer ID for specifications, stock, price, "
        "images and seller information. 10 credits.",
    ),
    "allegro_reviews": (
        "/v1/allegro/offers/{offer_id}/reviews",
        "get_product_reviews",
        Offer,
        "Read the sample of product reviews shown on an offer page. This "
        "is not a full review history. 5 credits.",
    ),
    "allegro_suggestions": (
        "/v1/allegro/suggestions",
        "get_suggestions",
        AllegroSuggestionQuery,
        "Complete a search phrase with suggested queries, labels and images. 2 credits.",
    ),
    "allegro_representative_offer": (
        "/v1/allegro/products/{product_id}/representative-offer",
        "get_representative_offer",
        RepresentativeOffer,
        "Resolve the representative offer ID and URL for a product UUID and market. 5 credits.",
    ),
    "allegro_product_reviews": (
        "/v1/allegro/products/{product_id}/reviews",
        "list_product_reviews",
        ProductReviews,
        "Page through product reviews by UUID with star filters, "
        "pros, cons and feature sentiment. 5 credits.",
    ),
    "allegro_seller_ratings": (
        "/v1/allegro/sellers/{seller_id}/ratings",
        "list_seller_ratings",
        SellerRatings,
        "Read seller feedback by numeric seller ID, including "
        "comments, reasons and rated offers. 5 credits.",
    ),
    "allegro_seller_summary": (
        "/v1/allegro/sellers/{login}/summary",
        "get_seller_summary",
        SellerSummary,
        "Resolve a seller login to its ID, recommendation "
        "percentage, feedback totals and account creation date. 5 credits.",
    ),
    "allegro_seller_shop": (
        "/v1/allegro/sellers/{login}/shop",
        "get_seller_shop",
        SellerSummary,
        "Get the shop name, seller ID and localized tabs by login. 5 credits.",
    ),
}
