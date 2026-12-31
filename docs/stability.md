# How steady the ranking is

Written by `sprawl build`; do not edit.

The draft ranks 995 of 1624 settlements. The other 629 have no mapped flooding.

Of the top 20, 17 have no hospital or clinic mapped within 2 km. That can be a gap in OpenStreetMap, not in services, so check it before trusting the order.

## One change at a time

The default is 50/50 weights, a 2 km cap, three flood years and both services.

| Change | Of the default top 20, still there | Rank agreement |
| --- | --- | --- |
| Weights 30% flooding, 70% distance | 16 | 0.97 |
| Distance capped at 1 km | 10 | 0.98 |
| Health only | 11 | 0.97 |
| Schools and community centres only | 15 | 0.95 |
| Without 2004 | 15 | 0.98 |
| Without 2007 | 17 | 0.99 |
| Without 2014 | 15 | 0.97 |
| Weights 70% flooding, 30% distance | 15 | 0.97 |
| Weights 90% flooding, 10% distance | 5 | 0.90 |

Rank agreement runs from -1 to 1 (Spearman), over the settlements both rankings hold.

## All 96 combinations

- 0 settlements are in the top 20 every time.
- 10 are there at least half the time.
- 12 of the default top 20 stay in the top 100 every time.
- 91 different settlements reach the top 20 at least once.
