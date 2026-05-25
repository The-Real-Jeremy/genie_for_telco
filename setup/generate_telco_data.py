# Databricks notebook source
# MAGIC %md
# MAGIC # Optus Telco Analytics Platform — Synthetic Data Generator
# MAGIC
# MAGIC Builds the 7 tables used throughout the Genie Code for Telco workshop.
# MAGIC Designed for an Australian mobile carrier with 50,000 subscribers across
# MAGIC every state and territory.
# MAGIC
# MAGIC Run this notebook once on serverless compute (or any cluster that can install
# MAGIC `faker`) before starting Module 1. The whole job takes around 2–3 minutes.
# MAGIC
# MAGIC | Table                  | Approx rows | Purpose                                 |
# MAGIC | ---------------------- | ----------- | --------------------------------------- |
# MAGIC | `raw_subscribers`      | 50 K        | Mobile subscribers, plans, devices      |
# MAGIC | `raw_usage_events`     | ~10 M       | Hourly voice / SMS / data usage rollups |
# MAGIC | `raw_bills`            | ~600 K      | Monthly bills in AUD                    |
# MAGIC | `raw_network_incidents`| ~5 K        | Cell-site outages and degradations      |
# MAGIC | `raw_weather`          | ~2.2 K      | State-level daily weather               |
# MAGIC | `raw_cell_sites`       | ~2 K        | 4G / 5G radio infrastructure            |
# MAGIC | `raw_promotions`       | ~20 K       | Retention / loyalty offers              |
# MAGIC
# MAGIC The data has deliberate quality problems planted in it so participants get
# MAGIC realistic cleaning exercises later in the workshop:
# MAGIC
# MAGIC * ~2% null `data_mb` values in usage events
# MAGIC * ~0.1% negative usage values (impossible)
# MAGIC * ~0.5% duplicate bills
# MAGIC * ~1% future-dated network incidents

# COMMAND ----------

# MAGIC %pip install faker
# MAGIC %restart_python

# COMMAND ----------

import math
import random
from datetime import datetime, timedelta

from faker import Faker
from pyspark.sql import functions as F
from pyspark.sql.types import (
    BooleanType,
    DoubleType,
    IntegerType,
    StringType,
    StructField,
    StructType,
)

# ---------- Configuration ----------------------------------------------------

CATALOG = "main"
SCHEMA = "jeremy_herbert_telco_workshop"

SUBSCRIBER_COUNT = 50_000
USAGE_METER_COUNT = 5_000           # logical "lines" producing CDR rollups
USAGE_START = "2025-01-01"
USAGE_END = "2025-03-31"
INCIDENT_COUNT = 5_000
CELL_SITE_COUNT = 2_000
PROMO_COUNT = 20_000
BILL_MONTHS = 12
BILL_START = datetime(2024, 4, 1)
WEATHER_DAYS = 365
WEATHER_START = datetime(2024, 4, 1)

SEED = 2025
random.seed(SEED)
Faker.seed(SEED)
fake = Faker("en_AU")

# ---------- Geography & domain reference data --------------------------------

STATES = ["NSW", "VIC", "QLD", "SA", "WA", "TAS", "ACT", "NT"]
STATE_POPULATION_WEIGHT = [0.32, 0.26, 0.20, 0.07, 0.10, 0.03, 0.015, 0.005]

# (city, postcode, latitude, longitude) tuples per state/territory.
CITIES_BY_STATE = {
    "NSW": [
        ("Sydney", "2000", -33.8688, 151.2093),
        ("Newcastle", "2300", -32.9283, 151.7817),
        ("Wollongong", "2500", -34.4278, 150.8931),
        ("Parramatta", "2150", -33.8150, 151.0011),
        ("Penrith", "2750", -33.7510, 150.6940),
        ("Tamworth", "2340", -31.0927, 150.9320),
        ("Wagga Wagga", "2650", -35.1082, 147.3598),
        ("Coffs Harbour", "2450", -30.2963, 153.1157),
    ],
    "VIC": [
        ("Melbourne", "3000", -37.8136, 144.9631),
        ("Geelong", "3220", -38.1499, 144.3617),
        ("Ballarat", "3350", -37.5622, 143.8503),
        ("Bendigo", "3550", -36.7570, 144.2794),
        ("Frankston", "3199", -38.1413, 145.1228),
        ("Shepparton", "3630", -36.3833, 145.3988),
    ],
    "QLD": [
        ("Brisbane", "4000", -27.4698, 153.0251),
        ("Gold Coast", "4217", -28.0167, 153.4000),
        ("Sunshine Coast", "4558", -26.6500, 153.0667),
        ("Townsville", "4810", -19.2590, 146.8169),
        ("Cairns", "4870", -16.9186, 145.7781),
        ("Toowoomba", "4350", -27.5598, 151.9507),
        ("Mackay", "4740", -21.1411, 149.1861),
    ],
    "SA": [
        ("Adelaide", "5000", -34.9285, 138.6007),
        ("Mount Gambier", "5290", -37.8314, 140.7832),
        ("Whyalla", "5600", -33.0250, 137.5246),
        ("Port Augusta", "5700", -32.4909, 137.7830),
    ],
    "WA": [
        ("Perth", "6000", -31.9505, 115.8605),
        ("Bunbury", "6230", -33.3271, 115.6414),
        ("Mandurah", "6210", -32.5269, 115.7217),
        ("Kalgoorlie", "6430", -30.7489, 121.4660),
        ("Broome", "6725", -17.9614, 122.2359),
        ("Geraldton", "6530", -28.7744, 114.6150),
    ],
    "TAS": [
        ("Hobart", "7000", -42.8821, 147.3272),
        ("Launceston", "7250", -41.4332, 147.1441),
        ("Devonport", "7310", -41.1796, 146.3514),
    ],
    "ACT": [
        ("Canberra", "2600", -35.2809, 149.1300),
        ("Belconnen", "2617", -35.2386, 149.0667),
    ],
    "NT": [
        ("Darwin", "0800", -12.4634, 130.8456),
        ("Alice Springs", "0870", -23.6980, 133.8807),
    ],
}

PLAN_CATALOGUE = [
    # (plan_code, plan_family, monthly_aud, included_data_gb, is_5g)
    ("PRE-S",  "prepaid",  20.0,   5.0,  False),
    ("PRE-M",  "prepaid",  35.0,  20.0,  True),
    ("PRE-L",  "prepaid",  50.0,  60.0,  True),
    ("POST-S", "postpaid", 49.0,  40.0,  True),
    ("POST-M", "postpaid", 69.0,  100.0, True),
    ("POST-L", "postpaid", 99.0,  200.0, True),
    ("BIZ-S",  "business", 89.0,  150.0, True),
    ("BIZ-L",  "business", 159.0, 500.0, True),
]
PLAN_WEIGHTS = [0.10, 0.15, 0.10, 0.18, 0.22, 0.13, 0.08, 0.04]

CUSTOMER_SEGMENTS = ["consumer", "small_business", "enterprise"]
SEGMENT_WEIGHTS = [0.78, 0.17, 0.05]

DEVICE_BRANDS = ["Apple", "Samsung", "Google", "Oppo", "Motorola", "Other"]
DEVICE_BRAND_WEIGHTS = [0.46, 0.34, 0.07, 0.05, 0.03, 0.05]

INCIDENT_CAUSES = [
    ("weather_storm", 0.22),
    ("backhaul_fibre_cut", 0.10),
    ("power_failure", 0.18),
    ("software_release", 0.08),
    ("congestion", 0.20),
    ("planned_maintenance", 0.12),
    ("equipment_fault", 0.10),
]
INCIDENT_CAUSE_NAMES = [c for c, _ in INCIDENT_CAUSES]
INCIDENT_CAUSE_WEIGHTS = [w for _, w in INCIDENT_CAUSES]

CELL_TECHS = ["4G", "4G+", "5G_sub6", "5G_mmwave"]
CELL_TECH_WEIGHTS = [0.40, 0.20, 0.35, 0.05]

PROMO_KINDS = ["data_top_up", "device_upgrade_offer", "retention_credit", "loyalty_bonus"]
PROMO_KIND_WEIGHTS = [0.40, 0.20, 0.25, 0.15]

# ---------- Schema setup -----------------------------------------------------

spark.sql(f"CREATE SCHEMA IF NOT EXISTS {CATALOG}.{SCHEMA}")
spark.sql(f"USE CATALOG {CATALOG}")
spark.sql(f"USE SCHEMA {SCHEMA}")
print(f"Target schema: {CATALOG}.{SCHEMA}")


def write_table(df, name):
    df.write.mode("overwrite").option("overwriteSchema", "true").saveAsTable(name)
    n = spark.table(name).count()
    print(f"  wrote {name:25s} → {n:>10,} rows")


def jitter_coords(lat, lon, sd=0.04):
    return (
        round(lat + random.gauss(0, sd), 6),
        round(lon + random.gauss(0, sd), 6),
    )

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_subscribers
# MAGIC One row per mobile subscriber. Account-level identifier is
# MAGIC `subscriber_id` (e.g. `SUB-000123`) — every downstream table joins back
# MAGIC to this column.

# COMMAND ----------

def build_subscribers():
    rows = []
    today = datetime.now().date()
    for i in range(1, SUBSCRIBER_COUNT + 1):
        segment = random.choices(CUSTOMER_SEGMENTS, SEGMENT_WEIGHTS)[0]
        state = random.choices(STATES, STATE_POPULATION_WEIGHT)[0]
        city, postcode, base_lat, base_lon = random.choice(CITIES_BY_STATE[state])
        lat, lon = jitter_coords(base_lat, base_lon)

        plan_idx = random.choices(range(len(PLAN_CATALOGUE)), PLAN_WEIGHTS)[0]
        plan_code, plan_family, monthly_price, included_gb, is_5g = PLAN_CATALOGUE[plan_idx]

        device_brand = random.choices(DEVICE_BRANDS, DEVICE_BRAND_WEIGHTS)[0]
        device_is_5g = is_5g and random.random() < 0.75

        signup = fake.date_between(start_date="-8y", end_date="-1m")
        contract_months = random.choice([0, 12, 24, 36])  # 0 = month-to-month / prepaid
        contract_end = signup + timedelta(days=contract_months * 30) if contract_months else None
        churn_risk_seed = random.random()  # used by analysts later, not predictive

        rows.append((
            f"SUB-{i:06d}",
            fake.name(),
            fake.email(),
            fake.phone_number(),
            fake.street_address(),
            city,
            state,
            postcode,
            segment,
            plan_code,
            plan_family,
            monthly_price,
            included_gb,
            device_brand,
            device_is_5g,
            str(signup),
            str(contract_end) if contract_end else None,
            random.random() < 0.15,           # has_paperless_billing
            random.random() < 0.22,           # has_loyalty_member
            round(churn_risk_seed, 4),
            lat,
            lon,
        ))
    return rows


subscriber_schema = StructType([
    StructField("subscriber_id", StringType()),
    StructField("full_name", StringType()),
    StructField("email", StringType()),
    StructField("phone_number", StringType()),
    StructField("street_address", StringType()),
    StructField("city", StringType()),
    StructField("state", StringType()),
    StructField("postcode", StringType()),
    StructField("segment", StringType()),
    StructField("plan_code", StringType()),
    StructField("plan_family", StringType()),
    StructField("monthly_price_aud", DoubleType()),
    StructField("included_data_gb", DoubleType()),
    StructField("device_brand", StringType()),
    StructField("device_supports_5g", BooleanType()),
    StructField("signup_date", StringType()),
    StructField("contract_end_date", StringType()),
    StructField("paperless_billing", BooleanType()),
    StructField("loyalty_member", BooleanType()),
    StructField("churn_score_seed", DoubleType()),
    StructField("latitude", DoubleType()),
    StructField("longitude", DoubleType()),
])

print("Generating subscribers…")
subscribers_df = spark.createDataFrame(build_subscribers(), schema=subscriber_schema)
subscribers_df = (
    subscribers_df
    .withColumn("signup_date", F.col("signup_date").cast("date"))
    .withColumn("contract_end_date", F.col("contract_end_date").cast("date"))
)
write_table(subscribers_df, "raw_subscribers")

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_usage_events
# MAGIC One row per (subscriber, hour). Each row carries `voice_minutes`,
# MAGIC `sms_count` and `data_mb` for that hour. Generated with Spark for speed.
# MAGIC
# MAGIC Diurnal pattern:
# MAGIC
# MAGIC * consumers: usage peaks mornings + evenings
# MAGIC * small_business: heavy during business hours
# MAGIC * enterprise: smoother profile with afternoon peak
# MAGIC
# MAGIC `data_mb` carries the planted DQ issues (~2% nulls, ~0.1% negative).

# COMMAND ----------

print(f"Generating ~{USAGE_METER_COUNT * 24 * 90:,} usage events…")

hours_df = spark.sql(f"""
    SELECT explode(sequence(
        timestamp('{USAGE_START}'),
        timestamp('{USAGE_END}'),
        interval 1 hour
    )) AS event_timestamp
""")

line_base = (
    spark.range(USAGE_METER_COUNT)
    .withColumn("line_id", F.format_string("LINE-%06d", F.col("id") + 1))
    .withColumn(
        "subscriber_id",
        F.format_string("SUB-%06d", (F.rand(seed=SEED) * SUBSCRIBER_COUNT).cast("int") + 1),
    )
    .withColumn(
        "segment",
        F.when(F.rand(seed=SEED + 1) < 0.78, F.lit("consumer"))
        .when(F.rand(seed=SEED + 1) < 0.95, F.lit("small_business"))
        .otherwise(F.lit("enterprise")),
    )
    .drop("id")
)

events_df = line_base.crossJoin(hours_df)
events_df = (
    events_df
    .withColumn("hour_of_day", F.hour("event_timestamp"))
    .withColumn("day_of_week", F.dayofweek("event_timestamp"))
    .withColumn("month", F.month("event_timestamp"))
)

# Australia is in the southern hemisphere; Dec–Feb is summer.
seasonal = (
    F.when(F.col("month").isin(12, 1, 2), 1.20)
    .when(F.col("month").isin(6, 7, 8), 0.95)
    .otherwise(1.05)
)

consumer_curve = (
    F.when(F.col("hour_of_day").between(0, 5), 0.10)
    .when(F.col("hour_of_day").between(6, 9), 0.70)
    .when(F.col("hour_of_day").between(17, 22), 1.10)
    .otherwise(0.45)
)
sb_curve = (
    F.when(F.col("hour_of_day").between(9, 17), 1.30)
    .when(F.col("hour_of_day").between(18, 21), 0.65)
    .otherwise(0.20)
)
ent_curve = (
    F.when(F.col("hour_of_day").between(8, 18), 1.10)
    .when(F.col("hour_of_day").between(19, 22), 0.75)
    .otherwise(0.35)
)

usage_curve = (
    F.when(F.col("segment") == "consumer", consumer_curve)
    .when(F.col("segment") == "small_business", sb_curve)
    .otherwise(ent_curve)
)

# Base values per segment (data_mb, voice_minutes, sms_count).
data_base = (
    F.when(F.col("segment") == "consumer", F.lit(180.0))
    .when(F.col("segment") == "small_business", F.lit(420.0))
    .otherwise(F.lit(900.0))
)
voice_base = (
    F.when(F.col("segment") == "consumer", F.lit(1.6))
    .when(F.col("segment") == "small_business", F.lit(5.0))
    .otherwise(F.lit(8.0))
)
sms_base = (
    F.when(F.col("segment") == "consumer", F.lit(0.6))
    .when(F.col("segment") == "small_business", F.lit(1.0))
    .otherwise(F.lit(0.4))
)

events_df = (
    events_df
    .withColumn("data_mb", F.round(data_base * usage_curve * seasonal * (0.75 + 0.5 * F.rand(seed=11)), 3))
    .withColumn("voice_minutes", F.round(voice_base * usage_curve * (0.5 + 1.0 * F.rand(seed=13)), 2))
    .withColumn("sms_count", F.round(sms_base * usage_curve * (0.4 + 1.2 * F.rand(seed=15)), 0).cast(IntegerType()))
)

# Planted DQ issues on data_mb only.
null_mask = F.rand(seed=21) < 0.02
neg_mask = (~null_mask) & (F.rand(seed=23) < 0.001)
events_df = events_df.withColumn(
    "data_mb",
    F.when(null_mask, F.lit(None).cast("double"))
    .when(neg_mask, -F.abs(F.col("data_mb")))
    .otherwise(F.col("data_mb")),
)

# Realistic flags.
events_df = (
    events_df
    .withColumn("is_business_hours", (F.col("hour_of_day").between(9, 17)) & (F.col("day_of_week").between(2, 6)))
    .withColumn("network_type", F.when(F.rand(seed=33) < 0.55, F.lit("5G")).otherwise(F.lit("4G")))
    .withColumn("roaming", F.rand(seed=35) < 0.012)
)

events_df = events_df.select(
    "line_id",
    "subscriber_id",
    "event_timestamp",
    "data_mb",
    "voice_minutes",
    "sms_count",
    "network_type",
    "is_business_hours",
    "roaming",
)

write_table(events_df, "raw_usage_events")

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_bills
# MAGIC One row per (subscriber, billing month). ~0.5% duplicate rows are seeded
# MAGIC for dedup exercises.

# COMMAND ----------

print("Generating bills…")

def build_bills():
    rows = []
    bill_seq = 1
    plan_lookup = {p[0]: p for p in PLAN_CATALOGUE}
    for i in range(1, SUBSCRIBER_COUNT + 1):
        # Use the same plan-distribution as subscribers (independent draw is fine
        # because we only use it to compute reasonable charges per row).
        plan_code = random.choices([p[0] for p in PLAN_CATALOGUE], PLAN_WEIGHTS)[0]
        plan_code_, _, monthly_aud, included_gb, _ = plan_lookup[plan_code]
        for m in range(BILL_MONTHS):
            period_start = BILL_START + timedelta(days=30 * m)
            month_label = period_start.strftime("%Y-%m")
            # Excess-data fees occasionally bump the bill.
            overage_gb = max(0, random.gauss(2, 4)) if random.random() < 0.35 else 0
            overage_charge = round(overage_gb * 5.0, 2)  # AUD 5/GB
            taxes = round((monthly_aud + overage_charge) * 0.10, 2)
            amount_due = round(monthly_aud + overage_charge + taxes, 2)
            is_delinquent = random.random() < 0.08
            amount_paid = 0.0 if is_delinquent else amount_due
            payment_date = (
                None if is_delinquent
                else str((period_start + timedelta(days=random.randint(8, 26))).date())
            )
            row = (
                f"BILL-{bill_seq:08d}",
                f"SUB-{i:06d}",
                month_label,
                plan_code_,
                round(monthly_aud, 2),
                round(overage_gb, 3),
                round(overage_charge, 2),
                round(taxes, 2),
                amount_due,
                amount_paid,
                payment_date,
                round(amount_due - amount_paid, 2),
                is_delinquent,
            )
            rows.append(row)
            bill_seq += 1
            # Seed duplicates ~0.5% of the time.
            if random.random() < 0.005:
                rows.append(row)
    return rows


bill_schema = StructType([
    StructField("bill_id", StringType()),
    StructField("subscriber_id", StringType()),
    StructField("billing_period", StringType()),
    StructField("plan_code", StringType()),
    StructField("plan_charge_aud", DoubleType()),
    StructField("overage_gb", DoubleType()),
    StructField("overage_charge_aud", DoubleType()),
    StructField("tax_aud", DoubleType()),
    StructField("amount_due_aud", DoubleType()),
    StructField("amount_paid_aud", DoubleType()),
    StructField("payment_date", StringType()),
    StructField("balance_aud", DoubleType()),
    StructField("is_delinquent", BooleanType()),
])

bills_df = spark.createDataFrame(build_bills(), schema=bill_schema)
bills_df = bills_df.withColumn("payment_date", F.col("payment_date").cast("date"))
write_table(bills_df, "raw_bills")

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_network_incidents
# MAGIC Outage / degradation events. Each carries lat/lon for map widgets and a
# MAGIC `severity` level. ~1% are future-dated so cleansing exercises have
# MAGIC something to find.

# COMMAND ----------

print("Generating network incidents…")

incident_rows = []
state_centroids = {
    "NSW": (-32.5, 147.0),
    "VIC": (-37.0, 144.5),
    "QLD": (-22.5, 145.0),
    "SA": (-30.0, 135.0),
    "WA": (-26.0, 121.0),
    "TAS": (-42.0, 146.5),
    "ACT": (-35.5, 149.0),
    "NT": (-19.0, 133.5),
}

for i in range(1, INCIDENT_COUNT + 1):
    state = random.choices(STATES, STATE_POPULATION_WEIGHT)[0]
    base_lat, base_lon = state_centroids[state]
    lat = round(base_lat + random.gauss(0, 1.4), 6)
    lon = round(base_lon + random.gauss(0, 1.4), 6)

    started_at = fake.date_time_between(start_date="-12M", end_date="now")
    duration_min = int(max(2, random.expovariate(1 / 90)) + 5)
    ended_at = started_at + timedelta(minutes=duration_min)

    # ~1% of incidents are accidentally future-dated.
    if random.random() < 0.01:
        started_at = datetime.now() + timedelta(days=random.randint(2, 45))
        ended_at = started_at + timedelta(minutes=duration_min)

    cause = random.choices(INCIDENT_CAUSE_NAMES, INCIDENT_CAUSE_WEIGHTS)[0]
    affected = random.randint(20, 9_000) if cause != "planned_maintenance" else random.randint(50, 1_200)
    severity = random.choices(["P1", "P2", "P3", "P4"], [0.05, 0.25, 0.45, 0.25])[0]

    incident_rows.append((
        f"INC-{i:06d}",
        state,
        cause,
        severity,
        str(started_at),
        str(ended_at),
        duration_min,
        affected,
        random.choice(["voice", "data", "voice+data", "sms"]),
        lat,
        lon,
    ))

incident_schema = StructType([
    StructField("incident_id", StringType()),
    StructField("state", StringType()),
    StructField("cause", StringType()),
    StructField("severity", StringType()),
    StructField("started_at", StringType()),
    StructField("ended_at", StringType()),
    StructField("duration_minutes", IntegerType()),
    StructField("affected_subscribers", IntegerType()),
    StructField("impacted_service", StringType()),
    StructField("latitude", DoubleType()),
    StructField("longitude", DoubleType()),
])

incidents_df = spark.createDataFrame(incident_rows, schema=incident_schema)
incidents_df = (
    incidents_df
    .withColumn("started_at", F.col("started_at").cast("timestamp"))
    .withColumn("ended_at", F.col("ended_at").cast("timestamp"))
)
write_table(incidents_df, "raw_network_incidents")

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_weather
# MAGIC Daily weather per state — drives correlation analyses between storms and
# MAGIC incidents.

# COMMAND ----------

print("Generating weather…")

# Rough climate per state/territory: (summer_max_c, winter_min_c, base_humidity_pct).
STATE_CLIMATE = {
    "NSW": (31, 5, 60),
    "VIC": (27, 3, 58),
    "QLD": (33, 11, 70),
    "SA": (35, 6, 35),
    "WA": (34, 8, 45),
    "TAS": (22, 1, 65),
    "ACT": (29, 0, 55),
    "NT": (35, 18, 55),
}

weather_rows = []
for day_offset in range(WEATHER_DAYS):
    d = WEATHER_START + timedelta(days=day_offset)
    # Use month phase to approximate southern-hemisphere seasonality.
    phase = math.cos((d.month - 1) * math.pi / 6)
    for state, (s_max, w_min, hum) in STATE_CLIMATE.items():
        spread = s_max - w_min
        temp_high = w_min + spread * (0.5 + 0.5 * phase) + random.gauss(0, 2.0)
        temp_low = temp_high - random.uniform(6, 13)
        humidity = max(0, min(100, hum + random.gauss(0, 9)))
        wind = max(0, random.gauss(18, 7))
        rain = round(random.expovariate(1 / 0.4), 2) if random.random() < 0.28 else 0.0
        weather_rows.append((
            str(d.date()),
            state,
            round(temp_high, 1),
            round(temp_low, 1),
            round(humidity, 1),
            round(wind, 1),
            rain,
            temp_high > 37,
            rain > 25,
        ))

weather_schema = StructType([
    StructField("date", StringType()),
    StructField("state", StringType()),
    StructField("temp_high_c", DoubleType()),
    StructField("temp_low_c", DoubleType()),
    StructField("humidity_pct", DoubleType()),
    StructField("wind_speed_kmh", DoubleType()),
    StructField("precipitation_mm", DoubleType()),
    StructField("is_heatwave", BooleanType()),
    StructField("is_heavy_rain", BooleanType()),
])

weather_df = spark.createDataFrame(weather_rows, schema=weather_schema).withColumn(
    "date", F.col("date").cast("date")
)
write_table(weather_df, "raw_weather")

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_cell_sites
# MAGIC Radio infrastructure inventory. The `congestion_index` column trends with
# MAGIC age — old sites tend to be saturated.

# COMMAND ----------

print("Generating cell sites…")
cell_rows = []
for i in range(1, CELL_SITE_COUNT + 1):
    state = random.choices(STATES, STATE_POPULATION_WEIGHT)[0]
    tech = random.choices(CELL_TECHS, CELL_TECH_WEIGHTS)[0]
    base_lat, base_lon = state_centroids[state]
    lat = round(base_lat + random.gauss(0, 1.2), 6)
    lon = round(base_lon + random.gauss(0, 1.2), 6)

    install = fake.date_between(start_date="-25y", end_date="-3m")
    age_years = (datetime.now().date() - install).days / 365.0
    failures = max(0, int(random.gauss(0.6 * age_years, 1.6)))
    congestion = min(100, max(2, random.gauss(45, 18) + age_years * 0.6))
    capacity_mbps = {"4G": 150, "4G+": 300, "5G_sub6": 1200, "5G_mmwave": 3500}[tech]

    cell_rows.append((
        f"CELL-{i:05d}",
        tech,
        state,
        str(install),
        str(fake.date_between(start_date="-2y", end_date="today")),
        failures,
        capacity_mbps,
        round(congestion, 1),
        random.choice(["urban_macro", "rural_macro", "small_cell", "indoor_das"]),
        lat,
        lon,
    ))

cell_schema = StructType([
    StructField("cell_site_id", StringType()),
    StructField("technology", StringType()),
    StructField("state", StringType()),
    StructField("install_date", StringType()),
    StructField("last_inspection_date", StringType()),
    StructField("twelve_month_failures", IntegerType()),
    StructField("capacity_mbps", IntegerType()),
    StructField("congestion_index", DoubleType()),
    StructField("site_type", StringType()),
    StructField("latitude", DoubleType()),
    StructField("longitude", DoubleType()),
])

cell_df = (
    spark.createDataFrame(cell_rows, schema=cell_schema)
    .withColumn("install_date", F.col("install_date").cast("date"))
    .withColumn("last_inspection_date", F.col("last_inspection_date").cast("date"))
)
write_table(cell_df, "raw_cell_sites")

# COMMAND ----------

# MAGIC %md
# MAGIC ## raw_promotions
# MAGIC Retention / loyalty offers sent to subscribers. Each row tells you whether
# MAGIC the offer was accepted and how much credit was paid out.

# COMMAND ----------

print("Generating promotions…")

promo_rows = []
for i in range(1, PROMO_COUNT + 1):
    promo_kind = random.choices(PROMO_KINDS, PROMO_KIND_WEIGHTS)[0]
    sub_id = f"SUB-{random.randint(1, SUBSCRIBER_COUNT):06d}"
    sent = fake.date_between(start_date="-12M", end_date="today")
    accepted = random.random() < {
        "data_top_up": 0.55,
        "device_upgrade_offer": 0.18,
        "retention_credit": 0.62,
        "loyalty_bonus": 0.70,
    }[promo_kind]
    credit_aud = round(random.uniform(5, 80), 2) if accepted else 0.0
    target_kpi = random.choice(["nps", "arpu_lift", "churn_reduction"])

    promo_rows.append((
        f"PROMO-{i:06d}",
        sub_id,
        promo_kind,
        str(sent),
        accepted,
        credit_aud,
        target_kpi,
    ))

promo_schema = StructType([
    StructField("promo_id", StringType()),
    StructField("subscriber_id", StringType()),
    StructField("promo_kind", StringType()),
    StructField("sent_date", StringType()),
    StructField("accepted", BooleanType()),
    StructField("credit_aud", DoubleType()),
    StructField("target_kpi", StringType()),
])

promos_df = spark.createDataFrame(promo_rows, schema=promo_schema).withColumn(
    "sent_date", F.col("sent_date").cast("date")
)
write_table(promos_df, "raw_promotions")

# COMMAND ----------

# MAGIC %md
# MAGIC ## Summary

# COMMAND ----------

print(f"\nOptus Telco Analytics Platform — generated in {CATALOG}.{SCHEMA}\n")
for tbl in [
    "raw_subscribers",
    "raw_usage_events",
    "raw_bills",
    "raw_network_incidents",
    "raw_weather",
    "raw_cell_sites",
    "raw_promotions",
]:
    cnt = spark.table(tbl).count()
    cols = len(spark.table(tbl).columns)
    print(f"  {tbl:25s} | {cnt:>10,} rows | {cols:>2} columns")

print("\nDone. Open guides/00-setup.md to start the workshop.")
