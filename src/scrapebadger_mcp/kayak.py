"""Kayak tool arguments and the SDK method behind each tool."""

from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field

Day = Annotated[str, Field(pattern=r"^\d{4}-\d{2}-\d{2}$")]
Code = Annotated[str, Field(pattern=r"^[A-Za-z]{3}$")]
HalfHour = Annotated[str, Field(pattern=r"^([01]\d|2[0-3]):(00|30)$")]


class NoArguments(BaseModel):
    model_config = ConfigDict(extra="forbid")


class KayakMarket(NoArguments):
    market: str = Field(
        "us",
        pattern=r"^[A-Za-z]{2}$",
        description=(
            "The country site to ask, as a two-letter code: it sets the currency and the language."
            " All of them: kayak_markets."
        ),
    )


class FlightSearch(KayakMarket):
    origin: Code | None = Field(
        None,
        description=(
            "Airport or city code to leave from, such as JFK or NYC. Required without legs."
        ),
    )
    destination: Code | None = Field(
        None,
        description="Airport or city code to fly to. Required without legs.",
    )
    departure_date: Day | None = Field(
        None,
        description=(
            "Day of the first flight. Required without legs. As YYYY-MM-DD, at most a year ahead."
        ),
    )
    return_date: Day | None = Field(
        None,
        description=(
            "Day of the flight back; leave it out for one way. As YYYY-MM-DD, at most a year ahead."
        ),
    )
    legs: str | None = Field(
        None,
        description=(
            "A multi-city trip of 2 to 6 flights instead of the four parameters above: NYC-"
            "LON:2027-03-10,LON-PAR:2027-03-15."
        ),
    )
    flexible_dates: Literal[
        "exact", "plus_1", "minus_1", "plus_minus_1", "plus_minus_2", "plus_minus_3"
    ] = Field(
        "exact",
        description="Also search the days around.",
    )
    nearby_origin_airports: bool = Field(False, description="Also search airports near the origin.")
    nearby_destination_airports: bool = Field(
        False,
        description="Also search airports near the destination.",
    )
    cabin_class: Literal["economy", "premium_economy", "business", "first"] = Field(
        "economy",
        description="Cabin.",
    )
    adults: int = Field(
        1,
        ge=1,
        le=9,
        description="Travelers of 18 or older. At most 9 travelers in all.",
    )
    children_ages: str | None = Field(
        None,
        description=(
            "Ages (0 to 17) of the children with a seat of their own, separated by commas, such as"
            " 4,9."
        ),
    )
    infants_on_lap: int = Field(
        0,
        ge=0,
        le=9,
        description="Infants under 2 without a seat, at most one for each adult.",
    )
    sort: Literal[
        "best",
        "price",
        "price_desc",
        "duration",
        "duration_desc",
        "departure_time",
        "departure_time_desc",
        "arrival_time",
        "arrival_time_desc",
        "return_departure_time",
        "return_arrival_time",
        "emissions",
    ] = Field(
        "best",
        description="Order of the results.",
    )
    stops: Literal["any", "nonstop", "max_1", "max_2"] = Field(
        "any",
        description="Most stops in each direction.",
    )
    airlines: str | None = Field(
        None,
        description="Only these airlines, as IATA codes separated by commas: BA,AA.",
    )
    exclude_airlines: str | None = Field(
        None,
        description="Not these airlines: FR,U2. Not together with airlines.",
    )
    alliance: Literal["oneworld", "skyteam", "star_alliance"] | None = Field(
        None,
        description="Only airlines of this alliance.",
    )
    providers: str | None = Field(
        None,
        description=(
            "Only offers of these providers: ids from filters.providers, separated by commas."
        ),
    )
    min_price: int | None = Field(None, ge=0, description="Lowest price, in the market's currency.")
    max_price: int | None = Field(
        None,
        ge=0,
        description="Highest price, in the market's currency.",
    )
    max_duration_minutes: int | None = Field(
        None,
        ge=30,
        le=6000,
        description="Longest flight time of a direction, in minutes.",
    )
    carry_on_included: bool = Field(False, description="Only fares with a carry-on bag.")
    checked_bag_included: bool = Field(False, description="Only fares with a checked bag.")
    page: int = Field(1, ge=1, le=100, description="The page, from 1.")
    limit: int = Field(20, ge=1, le=50, description="Results on a page.")
    max_offers: int = Field(5, ge=1, le=50, description="How many offers to list for each result.")
    max_wait: int = Field(
        30,
        ge=5,
        le=45,
        description=(
            "Seconds to wait for Kayak to finish the search. A search nobody made lately takes 15 "
            "to 45 s. When the time runs out the answer holds what was found until then, with "
            "complete: false."
        ),
    )


class FlightCalendar(KayakMarket):
    origin: Code = Field(description="Airport or city code to leave from.")
    destination: Code = Field(description="Airport or city code to fly to.")
    trip_type: Literal["round_trip", "one_way"] = Field(
        "round_trip",
        description="Prices of a round trip or of one way.",
    )


class Explore(KayakMarket):
    origin: Code = Field(description="Airport or city code to leave from.")
    departure_date: Day | None = Field(
        None,
        description=(
            "First day of the period to travel in; with return_date. As YYYY-MM-DD, at most a year"
            " ahead."
        ),
    )
    return_date: Day | None = Field(
        None,
        description=(
            "Last day of the period; with departure_date. As YYYY-MM-DD, at most a year ahead."
        ),
    )
    min_days: int | None = Field(None, ge=1, le=60, description="Shortest trip, in days.")
    max_days: int | None = Field(None, ge=1, le=60, description="Longest trip, in days.")
    max_price: int | None = Field(
        None,
        ge=1,
        description="Highest price, in the market's currency.",
    )
    nonstop: bool = Field(False, description="Only nonstop flights.")
    limit: int = Field(100, ge=1, le=2000, description="Destinations in the answer.")


class HotelSearch(KayakMarket):
    destination: str = Field(
        max_length=100,
        description=(
            "Where: a place_id of kayak_places such as city:28501, an airport code, or a name such"
            " as London, for which the first match is taken."
        ),
    )
    check_in: Day = Field(description="First night. As YYYY-MM-DD, at most a year ahead.")
    check_out: Day = Field(description="Day of departure. As YYYY-MM-DD, at most a year ahead.")
    adults: int = Field(2, ge=1, le=16, description="Adults in all rooms.")
    rooms: int = Field(1, ge=1, le=8, description="Rooms.")
    children_ages: str | None = Field(
        None,
        description="Ages of the children, separated by commas, such as 4,9.",
    )
    sort: Literal["recommended", "price", "price_desc", "rating", "stars", "distance"] = Field(
        "recommended",
        description="Order of the results.",
    )
    min_stars: int | None = Field(None, ge=2, le=5, description="Fewest stars.")
    min_rating: int | None = Field(None, ge=6, le=9, description="Lowest guest score out of 10.")
    min_price: int | None = Field(None, ge=0, description="Lowest price, in the market's currency.")
    max_price: int | None = Field(
        None,
        ge=0,
        description="Highest price, in the market's currency.",
    )
    free_cancellation: bool = Field(False, description="Only offers with free cancellation.")
    free_breakfast: bool = Field(False, description="Only offers with breakfast.")
    free_parking: bool = Field(False, description="Only hotels with free parking.")
    pay_later: bool = Field(False, description="Only offers paid at the hotel.")
    amenities: str | None = Field(
        None,
        description=(
            "Only hotels with these amenities: ids from filters.amenities, separated by commas, "
            "such as wifi,pool."
        ),
    )
    property_types: str | None = Field(
        None,
        description="Only these types: ids from filters.property_types, such as hotel,hostel.",
    )
    neighborhoods: str | None = Field(
        None,
        description="Only these neighborhoods: ids from filters.neighborhoods.",
    )
    providers: str | None = Field(
        None,
        description="Only offers of these providers: ids from filters.providers.",
    )
    page: int = Field(1, ge=1, le=200, description="The page, from 1.")
    max_offers: int = Field(5, ge=1, le=30, description="How many offers to list for each result.")
    max_wait: int = Field(
        30,
        ge=5,
        le=45,
        description=(
            "Seconds to wait for Kayak to finish the search. A search nobody made lately takes 15 "
            "to 45 s. When the time runs out the answer holds what was found until then, with "
            "complete: false."
        ),
    )


class HotelCalendar(KayakMarket):
    destination: str = Field(
        max_length=100,
        description=(
            "A city: a place_id of kayak_places such as city:28501, or a name such as London, for "
            "which the first match is taken. Kayak has no such calendar for a region, an airport "
            "or a landmark."
        ),
    )


class Hotel(KayakMarket):
    hotel_id: int = Field(
        ge=1,
        description="The hotel's id, hotel_id of a hotel search, such as 25341.",
    )


class HotelRates(KayakMarket):
    hotel_id: int = Field(
        ge=1,
        description="The hotel's id, hotel_id of a hotel search, such as 25341.",
    )
    check_in: Day = Field(description="First night. As YYYY-MM-DD, at most a year ahead.")
    check_out: Day = Field(description="Day of departure. As YYYY-MM-DD, at most a year ahead.")
    adults: int = Field(2, ge=1, le=16, description="Adults in all rooms.")
    rooms: int = Field(1, ge=1, le=8, description="Rooms.")
    children_ages: str | None = Field(
        None,
        description="Ages of the children, separated by commas, such as 4,9.",
    )


class HotelReviews(KayakMarket):
    hotel_id: int = Field(
        ge=1,
        description="The hotel's id, hotel_id of a hotel search, such as 25341.",
    )
    traveler_type: Literal["couples", "families", "friends", "solo", "business"] | None = Field(
        None,
        description="Only reviews by these travelers.",
    )
    min_score: int = Field(0, ge=0, le=10, description="Lowest score out of 10.")
    max_score: int = Field(10, ge=0, le=10, description="Highest score out of 10.")
    months: str | None = Field(
        None,
        description="Only stays in these months, as numbers separated by commas: 6,7,8.",
    )
    query: str | None = Field(None, max_length=100, description="Only reviews with this text.")
    page: int = Field(1, ge=1, le=1000, description="The page, from 1.")


class CarSearch(KayakMarket):
    pick_up_location: str = Field(
        max_length=100,
        description=(
            "Where to pick the car up: an airport code such as LAX, a place_id of kayak_places "
            "(airport or city), or a name."
        ),
    )
    drop_off_location: str | None = Field(
        None,
        max_length=100,
        description="Where to return it, when elsewhere.",
    )
    pick_up_date: Day = Field(
        description="Day of the pick-up. As YYYY-MM-DD, at most a year ahead.",
    )
    drop_off_date: Day = Field(
        description="Day of the return. As YYYY-MM-DD, at most a year ahead.",
    )
    pick_up_time: HalfHour = Field("12:00", description="Local time, on the hour or half hour.")
    drop_off_time: HalfHour = Field("12:00", description="Local time, on the hour or half hour.")
    driver_age: int | None = Field(
        None,
        ge=18,
        le=99,
        description="The driver's age: young and old drivers pay more.",
    )
    sort: Literal["recommended", "price", "distance", "rating"] = Field(
        "recommended",
        description="Order of the results.",
    )
    car_classes: str | None = Field(
        None,
        description=(
            "Only these classes: ids from filters.classes, separated by commas, such as small,suv."
        ),
    )
    agencies: str | None = Field(
        None,
        description="Only these rental companies: ids from filters.agencies, such as avis,hertz.",
    )
    transmission: Literal["automatic", "manual"] | None = Field(
        None,
        description="Only this transmission.",
    )
    fuel_types: str | None = Field(
        None,
        description="Only these: ids from filters.fuel_types, such as Hybrid,Electric.",
    )
    payment_types: str | None = Field(
        None,
        description="Only these: ids from filters.payment_types, such as POSTPAY.",
    )
    providers: str | None = Field(
        None,
        description="Only offers of these providers: ids from filters.providers.",
    )
    free_cancellation: bool = Field(False, description="Only offers with free cancellation.")
    min_price: int | None = Field(None, ge=0, description="Lowest price, in the market's currency.")
    max_price: int | None = Field(
        None,
        ge=0,
        description="Highest price, in the market's currency.",
    )
    page: int = Field(1, ge=1, le=200, description="The page, from 1.")
    limit: int = Field(15, ge=1, le=50, description="Results on a page.")
    max_offers: int = Field(5, ge=1, le=50, description="How many offers to list for each result.")
    max_wait: int = Field(
        30,
        ge=5,
        le=45,
        description=(
            "Seconds to wait for Kayak to finish the search. A search nobody made lately takes 15 "
            "to 45 s. When the time runs out the answer holds what was found until then, with "
            "complete: false."
        ),
    )


class CarCalendar(KayakMarket):
    location: str = Field(
        max_length=100,
        description="An airport code, a place_id of kayak_places (airport or city), or a name.",
    )


class PlaceQuery(KayakMarket):
    query: str = Field(
        min_length=1,
        max_length=100,
        description="A place's name or an airport code.",
    )
    type: Literal["any", "airport", "city"] = Field(
        "any",
        description="Only airports, or only cities.",
    )


OPERATIONS: dict[str, tuple[str, str, type[BaseModel], str]] = {
    "kayak_flights_search": (
        "/v1/kayak/flights/search",
        "search_flights",
        FlightSearch,
        "Flights for one way, a round trip or up to six legs, with every offer Kayak found: "
        "airline and agency prices, bags, change and cancellation terms, and the link to book. The"
        " answer also has the price trend, the cheapest, quickest and best price, and the filter "
        "values of the whole search. 10 credits; empty results free. Give origin, destination and "
        "departure_date (and return_date), or legs for a multi-city trip. Airport and city codes "
        "both work: kayak_places finds them.",
    ),
    "kayak_flights_calendar": (
        "/v1/kayak/flights/calendar",
        "get_flight_price_calendar",
        FlightCalendar,
        "What a route costs on each day of the coming year, as Kayak shows it in its date picker, "
        "with a low, medium or high mark. Use it to find the cheap days before a search. 5 "
        "credits; empty results free.",
    ),
    "kayak_flights_explore": (
        "/v1/kayak/flights/explore",
        "explore_destinations",
        Explore,
        "Everywhere one can fly from an airport and the lowest price Kayak knows for each place, "
        "cheapest first, with its dates, airline and stops. 5 credits; empty results free.",
    ),
    "kayak_hotels_search": (
        "/v1/kayak/hotels/search",
        "search_hotels",
        HotelSearch,
        "Hotels, apartments and hostels in a city, region or country, or near an airport or "
        "landmark, for a stay: prices at every provider, guest score, photos, amenities and the "
        "filter values of the whole search. About 25 hotels a page. 10 credits; empty results "
        "free.",
    ),
    "kayak_hotels_calendar": (
        "/v1/kayak/hotels/calendar",
        "get_hotel_calendar",
        HotelCalendar,
        "Which days of the coming year are low, medium or high for hotels in a city, as Kayak "
        "rates them. Levels only, no prices, and only for the days Kayak has rated: usually 100 to"
        " 340 of them, depending on the city and the market. 5 credits; empty results free.",
    ),
    "kayak_hotels_by_hotel_id": (
        "/v1/kayak/hotels/{hotel_id}",
        "get_hotel",
        Hotel,
        "One hotel: address, coordinates, stars, phone, check-in times, policies, all amenities, "
        "photos, and the landmarks, transport and airports around it. 5 credits.",
    ),
    "kayak_hotels_by_hotel_id_rates": (
        "/v1/kayak/hotels/{hotel_id}/rates",
        "get_hotel_rates",
        HotelRates,
        "Every rate Kayak has for one hotel and one stay, by provider and room, cheapest first. "
        "sign_in_required marks prices that Kayak shows to its members only. 5 credits; empty "
        "results free.",
    ),
    "kayak_hotels_by_hotel_id_reviews": (
        "/v1/kayak/hotels/{hotel_id}/reviews",
        "get_hotel_reviews",
        HotelReviews,
        "Guest reviews of a hotel from several sites, 10 a page, with the text, score and source. "
        "The first page also has what the reviews say together: pros, cons, topics and who travels"
        " there. 5 credits; empty results free.",
    ),
    "kayak_cars_search": (
        "/v1/kayak/cars/search",
        "search_rental_cars",
        CarSearch,
        "Rental cars at an airport or in a city, with the price at every provider, the rental "
        "company, seats, bags, transmission, fuel policy, mileage and deposit, and the filter "
        "values of the whole search. 10 credits; empty results free.",
    ),
    "kayak_cars_calendar": (
        "/v1/kayak/cars/calendar",
        "get_car_price_calendar",
        CarCalendar,
        "What a rental car costs on each day of the coming year in a place, with a low, medium or "
        "high mark. 5 credits; empty results free.",
    ),
    "kayak_places": (
        "/v1/kayak/places",
        "find_places",
        PlaceQuery,
        "The airports, cities, regions, landmarks and hotels that match a text, with their codes: "
        "airport_code for flights, place_id for hotels and cars. 2 credits; empty results free.",
    ),
    "kayak_markets": (
        "/v1/kayak/markets",
        "list_markets",
        NoArguments,
        "The 59 country sites of Kayak that the market parameter takes, with their currency and "
        "language. 1 credit.",
    ),
}
