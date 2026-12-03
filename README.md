# Taxi Route GA (CPSC 323 final project)

This is our project for finding a good order to visit a list of NYC taxi zones and ending back at the start. A regression predicts how long a taxi ride takes between any two zones, and a genetic algorithm uses those predicted times to pick the order.

This README is a working version so everyone knows where things are. I'll clean it up before we turn it in.

## Where we are

Part 1 (data + regression) is done. It lives in `predict.py`. You give it a list of zones and a time of day, and it gives you back a table of predicted minutes between every pair. The genetic algorithm, the evaluation, and the main program still need to be built. A* is optional.

## Folder layout

```
data/
  raw/        the original downloaded files, untouched
  cleaned/    files I made from the raw data
eda.ipynb                   cleaning the raw trip data
features_regression.ipynb   building features, testing them, training the final model
predict.py                  the function the genetic algorithm calls
ga.py                       the genetic algorithm (Person 2, not written yet)
baselines_eval.py           baselines and evaluation (Person 3, not written yet)
astar.py                    A* on the road map (Person 3, optional, not written yet)
main.py                     the program people actually run (Connor, not written yet)
README.md
```

## Data files

In `data/raw/`:
- `yellow_tripdata_2026-01.parquet`: every yellow taxi ride in January 2026 (pickup and dropoff time, zones, trip distance, etc.)
- `taxi_zone_lookup.csv`: zone number, zone name, and borough
- `taxi_zones/`: the shapefile with the shape of each zone (we use it to get the center of each zone)

In `data/cleaned/`:
- `clean_trips.parquet`: the trips after cleaning (rides under 1 minute or over 120 minutes removed, zero-distance rides removed, same-zone rides removed, and only zones 1 to 263). It also has the hour, weekday/weekend, and time of day (morning, afternoon, evening, night). It's about 50 MB, so it's parquet. The program can read it even though you can't open it like a csv.
- `clean_trips_sample.csv`: 1000 random rides from that file, so you can actually look at the data
- `zone_coords.csv`: the center of each zone (x and y in feet, plus lat and lon)
- `zone_speeds.csv`: for each zone, how many minutes per mile rides take when they start there and when they end there
- `weights.csv`: the numbers the regression learned. This is basically the trained model

`predict.py` only needs the last three files (`zone_coords.csv`, `zone_speeds.csv`, `weights.csv`).

## How to use predict.py

```python
from predict import predict_time_matrix

times = predict_time_matrix([161, 237, 132, 79], "afternoon", 0)
print(times.round(1))
print(times.loc[161, 132])   # minutes from zone 161 to zone 132
```

- The first input is a list of zone numbers (the LocationID numbers from `taxi_zone_lookup.csv`)
- The second is the time of day: `"morning"` (5:00am to 11:59am), `"afternoon"` (12:00pm to 5:59pm), `"evening"` (6:00pm to 9:59pm), or `"night"` (10:00pm to 4:59am)
- The third is 0 for a weekday and 1 for a weekend (it's optional, the default is weekday)
- You get back a table. Rows are where you start and columns are where you end, so `times.loc[a, b]` is the time going from a to b
- Going from a to b and from b to a are predicted separately, so they aren't always exactly the same. Make sure you read each leg in the direction you actually drive it
- A trip from a zone to itself is 0
- Run it from the main project folder or it won't find the csv files

## How good is the regression?

On rides the model never saw, the average miss is about 5 minutes (MAE 4.99, RMSE 7.50). So treat the times as good estimates, not exact answers. It's only trained on January 2026, so it doesn't know about other seasons, holidays, or weather.

## What you need installed

- `predict.py` only needs `pandas`
- The notebooks also use `geopandas`, `scikit-learn`, and `pyarrow`
- The A* part (optional) also needs `osmnx`

## Next steps

These lists are suggestions. If you find a better way once you start, change it at will.

### What our parts have to agree on

- `predict_time_matrix` is already built (it's in `predict.py`). There's no need for a fake version anymore, just use the real one
- The zone list you give it is the list of stops, and stop 0 is the first zone in the list (the start)
- A tour is a list of stop numbers that starts and ends at stop 0, like `[0, 3, 1, 2, 0]`. To get the time of one leg, use `times.iloc[a, b]`, which is the minutes going from stop a to stop b. Reading the table by number like this means you don't need the zone IDs
- The cap is 10 stops for now. Person 2 will test bigger sizes and we'll set the final cap from those results. We still need to decide if the start counts as one of the stops
- When your part works, tell Connor how to call it so `main.py` can use it
- Everyone commits their own file(s): `ga.py` (Person 2), `baselines_eval.py` and `astar.py` (Person 3), `main.py` (Connor). One branch each, and we merge into main when they work

### Who needs what from who (what can happen at the same time)

Person 2 and Person 3 can both start right now, because `predict_time_matrix` is already done. Most of their work doesn't overlap. Here's what depends on what:

- **Person 2 needs nothing from Person 3 to build the GA.** They only need the time table
- **Person 3 doesn't need anything from Person 2 for steps 1 to 4.** They get the time table the same way Person 2 does, by calling `predict_time_matrix`. That covers the scoring, the nearest-neighbor tour, the random tour, and brute force. The A* part doesn't need Person 2 either
- **Person 3 needs the GA for one thing:** the evaluation runs (step 5), where the GA's tours get compared to the others
- **So Person 2's first job** is to get a basic working version of the GA out, even if it's rough and not tuned yet, so Person 3 can plug it in. After that, Person 2 can tune it and run the size tests
- **While they wait,** Person 3 can test their evaluation code by using a stand-in in place of the GA (like the random tour), and then swap in the real one
- **Person 3's brute-force results help Person 2** check how good the GA's answers are and pick the cap, but Person 2 doesn't need to wait for them to start
- **`main.py` needs both the GA and the nearest-neighbor tour** to work, so it gets hooked up last

### Person 1 (Connor): data and regression (done)

Done:
- Downloaded January 2026 yellow taxi data, cleaned it, and found the center of each zone
- Built the features, tested them on a validation set, and picked the final ones
- Trained the regression, tested it once on the test set, and compared it to the average-time-per-zone-pair baseline
- Wrote `predict_time_matrix` and checked it gives the same answers as the scikit-learn model
- Cleaned up both notebooks

Still to do:
- Write `main.py` (see below)

### Person 2: genetic algorithm (name here)

Find the quickest order to visit a list of stops, starting and ending at stop 0. First job: get a basic working version out for Person 3 (see "Who needs what from who" above), then tune it.

- Fitness is 1 / total predicted time of the tour, including the trip back to stop 0, read from the table
- Pick and tune the settings (population size, generations, mutation rate) and write down what worked
- Test it on different numbers of stops (like 5, 8, 10, 15, and 20), different times of day, and weekday vs weekend
- Use those tests to decide where to set the cap on how many stops a user can enter. The cap should be realistic for what someone would actually do. Nobody is going to visit 50 taxi stops in a trip, and 10 is probably plenty. It should also be a size where the GA works well and runs fast. We're guessing 10. Bigger sizes (15, 20) are still worth testing as a stress test for the report, even if the program doesn't allow them. Person 3's brute-force results will help
- Save for each run: the best tour, its total predicted time, a convergence plot (best fitness each generation), and the runtime
- Report section: how the GA is set up, the settings we picked, the cap we chose and why, and the results

### Person 3 (name here): evaluation, baselines, and A* (optional)

**Your job in one sentence:** prove, with numbers, whether the GA's tours are actually good.

**What this part is for.** The GA gives us a tour, but a tour by itself doesn't tell us if it's any good. Your part is to measure how good it is by comparing it to other ways of making a tour. Most of the results in our report come from your part. Steps 1 to 4 don't need Person 2 (see "Who needs what from who" above). You get the time table yourself by calling `predict_time_matrix`.

**Steps (in `baselines_eval.py`, and `astar.py` if you get to step 6):**

1. **Scoring.** Add up the minutes of every leg of a tour, including the trip back to the start. Use this same scoring for everything below, so every method is scored the same way.

2. **A nearest-neighbor tour.** Start at stop 0. Each time, go to the closest stop you haven't visited yet (closest means the fewest predicted minutes from where you are). When everything is visited, go back to stop 0. This is the simple way a person would plan the trip. It isn't perfect, because it can leave you far from the start at the end, and that long trip back counts in the total. This is what we want the GA to beat, and it's the "baseline" the assignment asks for.

3. **A random tour.** Shuffle the stops into a random order. This shows how bad a tour can be when nobody is trying.

4. **Brute force.** For small sets of stops (up to about 10), try every possible order and keep the fastest one. That's the true best tour. It lets us say how close the GA gets to perfect. Also write down how long brute force takes at each size. When it gets too slow, that's the reason we need a GA, and it helps us pick the cap.

5. **The evaluation runs (needs Person 2's GA).** Make lots of random sets of zones (for example 30 sets at each size) for sizes like 5, 8, and 10, and for different times of day. For each set, get a tour from every method. The GA is random, so run it several times on each set. For each method, record the total minutes, how far above the best tour it is (as a percent), how much better it is than nearest-neighbor (as a percent), and how long it took to run. Then make tables and plots with the averages for each size. For bigger sizes like 15 and 20, brute force can't finish, so compare the GA to nearest-neighbor and random only.

6. **A\* on the road map (optional, but nice to have).** Steps 1 to 5 already cover the evaluation the assignment asks for, so skip this one if time is tight. If you do it:
   - **Load the road map.** Use OSMnx to download the NYC road network (the download and setup are slow, so start early). The map is a graph: the nodes are intersections, and the edges are road segments with a length. Use the directed version so one-way streets count.
   - **Snap each zone to the map.** A taxi zone is an area, not a spot on the road map, so A* can't start or end at a zone directly. For each stop, take the center of the zone (the `lat` and `lon` columns in `zone_coords.csv`) and find the closest intersection on the map. OSMnx has a function for this (`nearest_nodes`; it wants longitude first, then latitude). That intersection stands in for the zone. Do it once per stop and keep the node IDs
   - **Run A\* between those intersections.** Use road length as the cost and straight-line distance as the heuristic (use the class version if possible). Add up the road distance of every leg of a tour, including the trip back to the start. OSMnx gives lengths in meters, so convert to miles (divide by 1609.34) to match the taxi data
   - **Check that it's realistic.** Compare the A* road distance to the taxi meter distance for the same pairs of zones. For the meter distance, take the average `trip_distance` for each pair from `data/cleaned/clean_trips.parquet`. They won't match exactly. A zone center isn't always on a road (it can land in a park), the closest intersection can be a block or two away, and the meter number is an average over many rides that don't all start at the center. We're checking that they're close, not identical

**Report section:** the baselines and the evaluation results, plus the A* comparison if it got done.

A note on A*: it's optional. If it doesn't get done, `main.py` prints straight-line miles instead of road distance, and we say in the report that we didn't use A*.

### main.py: the program people actually run (Connor)

This is what we demo. It asks the user questions, runs everything, and prints the answer. It asks for:

1. **Starting zone.** The user can type a zone name, or type `list` to see the zones. The list is shown a page at a time (about 20 per page), and the user can also be pointed to `data/raw/taxi_zone_lookup.csv`, which has every zone and its borough
2. **Stops to visit.** The user enters zones one at a time (using `list` again if they need it) and types `done` when finished. The program stops them at the cap and says why. It asks again if a zone isn't valid
3. **Day and time.** The user enters the day of the week and the time (like Tuesday, 3:30 pm). The program turns that into the time bin (morning, afternoon, evening, or night) and weekday or weekend

Then it builds the time table with `predict_time_matrix`, runs the GA and the nearest-neighbor tour, and prints:

- The fastest tour found by the GA, with zone names, total predicted minutes, and distance (road miles from A* if it's done, otherwise straight-line miles)
- The nearest-neighbor tour for comparison, with the same numbers

### Everyone

- Run the whole thing end to end on a few zone sets
- Report (3 to 5 pages): everyone writes their own section, then we write the intro, how the parts connect, and the conclusion together
- Presentation: everyone explains and demos their own part

### Rough timeline

- Dec 2: Part 1 done
- Dec 3 to 9: Person 2 gets a basic working GA out first (aim for around Dec 5), then tunes it and runs the size tests. Person 3 builds the scoring, baselines, and brute force at the same time
- Dec 10 to 13: Person 3 runs the evaluation with the real GA (and A* if there's time). `main.py` hooked up
- Dec 14 to 15: write the report and clean up the repo
- Dec 16: submit. Dec 17: present