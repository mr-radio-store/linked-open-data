import random
import math
import matplotlib.pyplot as plt
from rdflib import Graph, Namespace, Literal
from rdflib.namespace import XSD, RDFS

# =========================
# CONFIGURATION
# =========================
ASEAN_COUNTRIES = [
    "cambodia",
    "indonesia",
    "malaysia",
    "philippines",
    "thailand",
    "vietnam"
]

CATEGORIES = ["agriculture", "industry", "services"]
YEARS = range(1950, 2021)

EX = Namespace("http://example.org/asean#")
g = Graph()

# =========================
# SHOCK FUNCTIONS
# =========================

def financial_crisis_shock(year):
    if year in range(1997, 1999):
        return -5
    if year in range(2008, 2010):
        return -3
    return 0

def pandemic_shock(year):
    if year == 2020:
        return -7
    return 0

def demographic_shift(year):
    if year > 2000:
        return -0.02 * (year - 2000)
    return 0

# =========================
# BUILD RDF DATASET
# =========================

for country in ASEAN_COUNTRIES:

    country_uri = EX[country]
    g.add((country_uri, RDFS.label, Literal(country)))

    for year in YEARS:

        base_growth = 2 + 0.03 * (year - 1950)
        shock = financial_crisis_shock(year) + pandemic_shock(year)
        demo_effect = demographic_shift(year)

        for cat in CATEGORIES:

            obs_uri = EX[f"{country}_{year}_{cat}"]

            male_participation = 85 - 0.01*(year-1950)
            female_participation = 60 + 0.1*(year-1950)/2

            if cat == "agriculture":
                cat_modifier = -0.5 * (year - 1950) / 70
            elif cat == "industry":
                cat_modifier = 0.3
            else:
                cat_modifier = 0.6

            male_income_growth = (
                base_growth
                + cat_modifier
                + shock
                + demo_effect
                + random.gauss(0, 0.5)
            )

            female_income_growth = (
                base_growth
                + cat_modifier
                + shock
                + demo_effect
                + 0.2
                + random.gauss(0, 0.5)
            )

            g.add((country_uri, EX.hasEmploymentObservation, obs_uri))
            g.add((obs_uri, EX.year, Literal(year, datatype=XSD.integer)))
            g.add((obs_uri, EX.category, Literal(cat)))
            g.add((obs_uri, EX.male_income_growth, Literal(round(male_income_growth,2))))
            g.add((obs_uri, EX.female_income_growth, Literal(round(female_income_growth,2))))

# =========================
# SPARQL QUERY
# =========================

query = """
PREFIX ex: <http://example.org/asean#>

SELECT ?year (AVG(?mg) AS ?avgMale) (AVG(?fg) AS ?avgFemale)
WHERE {
    ?country ex:hasEmploymentObservation ?obs .
    ?obs ex:year ?year .
    ?obs ex:male_income_growth ?mg .
    ?obs ex:female_income_growth ?fg .
}
GROUP BY ?year
ORDER BY ?year
"""

years = []
male_avg = []
female_avg = []

for row in g.query(query):
    years.append(int(row.year))
    male_avg.append(float(row.avgMale))
    female_avg.append(float(row.avgFemale))

# =========================
# GRAPH OUTPUT
# =========================

plt.figure(figsize=(12,6))
plt.plot(years, male_avg, label="Male Income Growth %")
plt.plot(years, female_avg, label="Female Income Growth %")

plt.axvline(1997)
plt.axvline(2008)
plt.axvline(2020)

plt.title("ASEAN Income Growth % (1950–2020)")
plt.xlabel("Year")
plt.ylabel("Average Real Income Growth %")
plt.legend()

plt.savefig("asean_income_growth.jpg")
plt.close()

print("Graph saved as asean_income_growth.jpg")