import pandas as pd

def export_excel(
    comparison
):

    df = pd.DataFrame(
        comparison
    )

    file_name = (
        "comparison.xlsx"
    )

    df.to_excel(
        file_name,
        index=False
    )

    return file_name