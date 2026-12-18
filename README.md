# Regional Indicators

Compare monthly economic indicators with the same month a year earlier. Regional Indicators turns a tidy CSV into a consistent table of absolute and percentage changes for each region and indicator.

It is designed for analysts working with published employment, business-count, price, or other regional series. It runs locally with Python 3.10 or newer and has no runtime dependencies.

## Quick start

~~~sh
python -m pip install -e .
regional-indicators examples/regions.csv
regional-indicators examples/regions.csv --region North --format json
~~~

Without installation, set PYTHONPATH to the src directory and run the package with python -m regional_indicators.

## Input

~~~csv
region,period,indicator,value,unit
North,2024-01,employment,8200,persons
North,2025-01,employment,8410,persons
~~~

Each row identifies one region, month, and indicator. Months use YYYY-MM. Values must be finite decimal numbers. Each indicator must use the same unit throughout the input. Duplicate observations and missing fields are rejected.

The example data is synthetic. For real analysis, use a published source with consistent geographic boundaries, definitions, units, and revision dates. See [data preparation](docs/data.md).

## Output

CSV is the default. Use --format json for JSON, and pass - to read standard input. The percent field is rounded to four decimal places. Decimal values are serialized as strings in JSON to preserve their representation.

The status field is ok, missing_base, or nonpositive_base. Missing or nonpositive bases do not produce a percentage. A nonpositive base still produces an absolute difference.

## Development

~~~sh
python -m pip install -e .
python -m unittest discover -s tests -v
~~~

See [methods](docs/methods.md) for calculation details and [CONTRIBUTING.md](CONTRIBUTING.md) for the development workflow.

## License

MIT. See [LICENSE](LICENSE).
