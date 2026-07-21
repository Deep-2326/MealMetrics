# Data Dictionary

MealMetrics accepts flexible CSV exports and normalizes common column names into these canonical fields.

| Canonical field | Meaning | Example source names |
| --- | --- | --- |
| `date` | Order date | `Date`, `Order Date` |
| `restaurant` | Restaurant or merchant | `Restaurant`, `Vendor` |
| `items` | Ordered item description | `Items`, `Dish` |
| `amount` | Food subtotal or order amount | `Amount`, `Total`, `Bill` |
| `gross_spend` | Engineered total spend | `amount + delivery_charge + tip` |
| `cuisine` | Cuisine/category | `Category`, `Cuisine` |
| `time_of_day` | Meal or delivery slot | `Time_of_Day`, `Time of Day` |
| `delivery_charge` | Delivery fee | `Delivery_Charge`, `Delivery Fee` |
| `tip` | Tip paid | `Tip`, `Tips` |
| `payment_method` | Payment method | `Payment_Method`, `Payment Method` |
| `platform` | Delivery app | `Platform`, `App`, `Service` |
| `day_type` | Weekday/weekend flag | `Day Type` |
| `delivery_time_minutes` | Delivery time in minutes | `Delivery Time (mins)` |
| `delivery_time_hours` | Delivery time in hours | `Delivery Time (hrs)` |

Engineered calendar fields include `year`, `month`, `month_name`, `month_period`, `week`, `weekday`, `weekday_number`, `day`, and `is_weekend`.

