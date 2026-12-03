# predict.py
# Predicts how many minutes a taxi ride takes between NYC taxi zones.
#
# The only function you need to call is predict_time_matrix (bottom of the file).
# Everything above it is helper stuff that it uses.
#
# Example:
#   from predict import predict_time_matrix
#   times = predict_time_matrix([161, 237, 132, 79], "afternoon", 0)
#   times.loc[161, 132]   # minutes from zone 161 to zone 132
#
# Run this from the main project folder (the one with the data folder in it),
# otherwise the file paths below won't be found.

import pandas as pd

# load the three files the notebook saved
coords = pd.read_csv("data/cleaned/zone_coords.csv")    # where each zone is
speeds = pd.read_csv("data/cleaned/zone_speeds.csv")    # how slow traffic is around each zone
weights = pd.read_csv("data/cleaned/weights.csv")       # the regression weights

# turn the tables into dictionaries so we can look things up by zone id
# x and y are positions in feet (for straight line distance), lat and lon are used as features
zone_x = {}
zone_y = {}
zone_lat = {}
zone_lon = {}
for i in range(len(coords)):
    zone_id = coords.loc[i, "LocationID"]
    zone_x[zone_id] = coords.loc[i, "x"]
    zone_y[zone_id] = coords.loc[i, "y"]
    zone_lat[zone_id] = coords.loc[i, "lat"]
    zone_lon[zone_id] = coords.loc[i, "lon"]

# minutes per mile for rides starting in a zone, and for rides ending in a zone
start_speed = {}
end_speed = {}
for i in range(len(speeds)):
    zone_id = speeds.loc[i, "LocationID"]
    start_speed[zone_id] = speeds.loc[i, "PU_speed"]
    end_speed[zone_id] = speeds.loc[i, "DO_speed"]

# feature name -> weight (the last one is the intercept)
weight_of = {}
for i in range(len(weights)):
    weight_of[weights.loc[i, "feature"]] = weights.loc[i, "weight"]

# the three airport zones (EWR, JFK, LaGuardia)
airports = [1, 132, 138]


# helper: predicts one trip. you don't need to call this one directly
def predict_one(start, end, time_bin, is_weekend):
    if time_bin not in ["morning", "afternoon", "evening", "night"]:
        raise ValueError("time_bin must be morning, afternoon, evening, or night")

    # straight line distance between the two zone centers, in miles
    dx = zone_x[start] - zone_x[end]
    dy = zone_y[start] - zone_y[end]
    miles = (dx ** 2 + dy ** 2) ** 0.5 / 5280

    # yes/no flags for time of day (night is the base case so it has no flag)
    morning = 0
    afternoon = 0
    evening = 0
    if time_bin == "morning":
        morning = 1
    elif time_bin == "afternoon":
        afternoon = 1
    elif time_bin == "evening":
        evening = 1

    # 1 if either end of the trip is an airport
    airport = 0
    if start in airports or end in airports:
        airport = 1

    # build the same 15 features the model was trained on
    features = {}
    features["straight_miles"] = miles
    features["PU_lat"] = zone_lat[start]
    features["PU_lon"] = zone_lon[start]
    features["DO_lat"] = zone_lat[end]
    features["DO_lon"] = zone_lon[end]
    features["miles_x_morning"] = miles * morning
    features["miles_x_afternoon"] = miles * afternoon
    features["miles_x_evening"] = miles * evening
    features["miles_x_weekend"] = miles * is_weekend
    features["miles_x_airport"] = miles * airport
    features["miles_sqrt"] = miles ** 0.5
    features["PU_speed"] = start_speed[start]
    features["DO_speed"] = end_speed[end]
    features["miles_x_PU_speed"] = miles * start_speed[start]
    features["miles_x_DO_speed"] = miles * end_speed[end]

    # prediction = intercept + each feature times its weight
    total = weight_of["intercept"]
    for name in features:
        total = total + features[name] * weight_of[name]
    return total


# THIS IS THE ONE TO USE
# zone_ids: list of taxi zone ids, like [161, 237, 132, 79]
# time_bin: "morning" (5:00am to 11:59am), "afternoon" (12:00pm to 5:59pm),
#           "evening" (6:00pm to 9:59pm), or "night" (10:00pm to 4:59am)
# is_weekend: 0 for a weekday, 1 for a weekend
# returns a table of predicted minutes. rows are where you start, columns are where you end,
# so times.loc[a, b] is the time going from a to b. going b to a can be a bit different.
# a trip from a zone to itself is 0.
def predict_time_matrix(zone_ids, time_bin, is_weekend=0):
    for z in zone_ids:
        if z not in zone_x:
            raise ValueError("unknown zone id: " + str(z))

    matrix = []
    for start in zone_ids:
        row = []
        for end in zone_ids:
            if start == end:
                row.append(0)
            else:
                row.append(float(predict_one(start, end, time_bin, is_weekend)))
        matrix.append(row)
    return pd.DataFrame(matrix, index=zone_ids, columns=zone_ids)