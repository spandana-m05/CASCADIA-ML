import pandas as pd
from pathlib import Path


def load_emdat_data(file_path="data/real/emdat.xlsx"):
    """
    Load and clean historical disaster records from EM-DAT.
    """

    file_path = Path(file_path)

    if not file_path.exists():
        raise FileNotFoundError(
            f"EM-DAT file not found: {file_path.resolve()}"
        )

    # Read the Excel dataset
    df = pd.read_excel(file_path)

    # Clean column names
    df.columns = df.columns.astype(str).str.strip()

    # Required columns from your EM-DAT file
    required_columns = [
        "DisNo.",
        "Disaster Type",
        "Disaster Subtype",
        "Country",
        "ISO",
        "Start Year",
        "Start Month",
        "Start Day",
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    missing_columns = [
        column for column in required_columns
        if column not in df.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing EM-DAT columns: {missing_columns}"
        )

    # Convert numerical columns safely
    numeric_columns = [
        "Start Year",
        "Start Month",
        "Start Day",
        "Total Deaths",
        "Total Affected",
        "Total Damage ('000 US$)"
    ]

    for column in numeric_columns:
        df[column] = pd.to_numeric(
            df[column],
            errors="coerce"
        )

    # Create event date
    # Missing month/day are temporarily set to 1
    # so year-only records can still be represented.
    date_parts = pd.DataFrame({
        "year": df["Start Year"],
        "month": df["Start Month"].fillna(1),
        "day": df["Start Day"].fillna(1)
    })

    df["Event Date"] = pd.to_datetime(
        date_parts,
        errors="coerce"
    )

    # Identify date precision
    df["Date Precision"] = "Day"

    df.loc[
        df["Start Month"].isna(),
        "Date Precision"
    ] = "Year"

    df.loc[
        df["Start Month"].notna()
        & df["Start Day"].isna(),
        "Date Precision"
    ] = "Month"

    # Return cleaned historical disaster records
    return df


if __name__ == "__main__":

    emdat_df = load_emdat_data()

    print("\nEM-DAT loaded successfully!")

    print("Total disaster records:", len(emdat_df))

    print(
        "Year range:",
        int(emdat_df["Start Year"].min()),
        "to",
        int(emdat_df["Start Year"].max())
    )

    print("\nDisaster types:")
    print(emdat_df["Disaster Type"].value_counts().head(10))

    print("\nFirst 5 records:")
    print(
        emdat_df[
            [
                "DisNo.",
                "Disaster Type",
                "Country",
                "Start Year",
                "Total Deaths",
                "Total Affected"
            ]
        ].head().to_string(index=False)
    )