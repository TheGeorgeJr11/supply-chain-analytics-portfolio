"""Shared CSV loading and structural validation utilities."""

import csv


def load_validated_csv(filename, required_columns):
    """Load CSV records and validate their structure."""

    required_columns = set(required_columns)

    if not required_columns:
        raise ValueError(
            "At least one required column must be specified."
        )

    with open(
        filename,
        mode="r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        try:
            reader = csv.DictReader(file, strict=True)

            headers = reader.fieldnames

            if not headers:
                raise ValueError(
                    "CSV file is empty or missing a header."
                )

            if any(not header.strip() for header in headers):
                raise ValueError(
                    "CSV file contains an empty column header."
                )

            if len(headers) != len(set(headers)):
                raise ValueError(
                    "CSV file contains duplicate column headers."
                )

            missing_columns = required_columns - set(headers)

            if missing_columns:
                missing = ", ".join(sorted(missing_columns))

                raise ValueError(
                    f"CSV file is missing required columns: {missing}"
                )

            records = []

            for row in reader:

                line_number = reader.line_num

                if None in row:
                    raise ValueError(
                        f"CSV line {line_number} contains extra fields."
                    )

                for column in headers:

                    if row[column] is None:
                        raise ValueError(
                            f"CSV line {line_number} has a missing "
                            f"field: {column}"
                        )

                for column in required_columns:

                    if not row[column].strip():
                        raise ValueError(
                            f"CSV line {line_number} has an empty "
                            f"required value: {column}"
                        )

                records.append(row)

            if not records:
                raise ValueError(
                    "CSV file contains no data records."
                )

            return records

        except csv.Error as error:
            raise ValueError(
                f"Malformed CSV near line {reader.line_num}: {error}"
            ) from error
