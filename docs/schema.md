# Hotel Bookings Schema

Source file: `../hotel_bookings.csv`

Table name used by this project: `hotel_bookings`

Important columns:

- `hotel`: Hotel category, usually `City Hotel` or `Resort Hotel`.
- `is_canceled`: Binary cancellation flag. `1` means canceled and `0` means not canceled.
- `lead_time`: Days between booking date and arrival date.
- `arrival_date_year`: Arrival year.
- `arrival_date_month`: Arrival month name.
- `arrival_date_week_number`: Arrival week number.
- `arrival_date_day_of_month`: Arrival day of month.
- `stays_in_weekend_nights`: Number of weekend nights.
- `stays_in_week_nights`: Number of weekday nights.
- `adults`, `children`, `babies`: Guest counts.
- `meal`: Meal package.
- `country`: Guest country code.
- `market_segment`: Booking market segment.
- `distribution_channel`: Booking distribution channel.
- `is_repeated_guest`: Binary repeated guest flag.
- `previous_cancellations`: Number of previous canceled bookings.
- `previous_bookings_not_canceled`: Number of previous non-canceled bookings.
- `reserved_room_type`: Reserved room type.
- `assigned_room_type`: Assigned room type.
- `booking_changes`: Number of changes made to the booking.
- `deposit_type`: Deposit category.
- `agent`: Travel agency identifier. Missing values mean no known agent.
- `company`: Company identifier. Missing values mean no known company.
- `days_in_waiting_list`: Days on waiting list.
- `customer_type`: Customer type.
- `adr`: Average daily rate.
- `required_car_parking_spaces`: Required parking spaces.
- `total_of_special_requests`: Number of special requests.
- `reservation_status`: Final reservation status.
- `reservation_status_date`: Date when reservation status was last updated.

Common SQL aggregations:

- Cancellation rate: `AVG(CASE WHEN is_canceled = 1 THEN 1.0 ELSE 0 END)`.
- Booking volume: `COUNT(*)`.
- Average lead time: `AVG(lead_time)`.
- Average daily rate: `AVG(adr)`.
- Family bookings: rows where `children > 0 OR babies > 0`.

