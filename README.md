The US exported 5.7 million barrels of crude oil a day in May 2026, more than in any month before. Japan took over a million of them, up from 100,000 on average in 2025. This dataset has US crude oil exports by month since 1973 and by destination since 1993.

## What stands out

- **Exports jumped when Gulf oil was held up.** They went from 4 million barrels a day in March 2026 to 5.6 million in April and 5.7 million in May. The US Energy Information Administration (EIA) says [the disruption in the Strait of Hormuz](https://www.eia.gov/todayinenergy/detail.php?id=67825), the way out of the Persian Gulf, raised demand for US oil. By July exports were back at 3.6 million.
- **Japan turned to America.** It bought 100,000 barrels a day on average in 2025 and 1.1 million in May 2026. In September it was still 380,000.
- **China stopped buying.** In May 2020 it was the largest customer, with 1.3 million barrels a day. The last US crude shipped there in this data is from February 2025.
- **It is a young trade.** From 1975 to the end of 2015 US law banned most crude exports. In 2014 the US sold 350,000 barrels a day abroad, mostly to Canada, one of the few exceptions. In 2025 it sold 4 million.

## Data

- `data/monthly.csv`: one row per month: the total and six main destinations, in thousand barrels a day.
- `data/by-country.csv`: one row per destination and month. A month with none, or under 500 barrels a day, has no row.

## Caveats

- **This is crude oil only.** Petrol, diesel, propane and other products are not included, and the US exports more of those than of crude.
- **The destination is where the ship was bound.** The Netherlands leads the list, with 22% in 2025. Rotterdam is Europe's main oil port, so not all of that oil need stay in the country.
- **Shipments to US territories count as exports.** In 1995 nearly all went to the US Virgin Islands.
- **The ban had exceptions.** Between 1978 and 1982 the US still exported 160,000 to 290,000 barrels a day.
- **Monthly figures jump about.** One tanker can carry up to 2 million barrels, which is 67,000 barrels a day for a month.
- **The US still imports crude too**, more than it exports; see [US crude oil imports](https://datahub.io/core/us-crude-oil-imports).

## Source and licence

US Energy Information Administration, [Exports by Destination](https://www.eia.gov/dnav/pet/pet_move_expc_a_EPC0_EEX_mbblpd_m.htm), release of 30 November 2026, retrieved 26 December 2026. US government work in the [public domain](https://www.eia.gov/about/copyrights_reuse.php). We gave the columns plain names, dropped empty months and added country codes.

See also [US LNG exports](https://datahub.io/core/us-lng-exports-by-country), [US oil production](https://datahub.io/core/us-oil-production-weekly) and [world oil supply and demand](https://datahub.io/core/world-oil-supply-and-demand).

## Upkeep

Updated monthly: the EIA publishes at the end of each month, with figures for two months earlier, and a job fetches and checks them. Figures quoted here and in the chart text are as of the November 2026 release.
