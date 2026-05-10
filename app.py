from flask import Flask, render_template, request, send_file
import pandas as pd
import os

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
PROCESSED_FOLDER = "processed"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

df_global = None

@app.route("/", methods=["GET", "POST"])
def index():
    global df_global

    table = None
    columns = []

    if request.method == "POST":

        # Upload CSV
        if "csv_file" in request.files:
            file = request.files["csv_file"]

            if file.filename != "":
                filepath = os.path.join(UPLOAD_FOLDER, file.filename)
                file.save(filepath)

                df_global = pd.read_csv(filepath)

        # Sort
        if df_global is not None:

            sort_column = request.form.get("sort_column")
            sort_order = request.form.get("sort_order")

            if sort_column:
                ascending = True if sort_order == "asc" else False
                df_global = df_global.sort_values(by=sort_column, ascending=ascending)

            # Filter
            filter_column = request.form.get("filter_column")
            filter_value = request.form.get("filter_value")

            if filter_column and filter_value:
                df_global = df_global[
                    df_global[filter_column]
                    .astype(str)
                    .str.contains(filter_value, case=False)
                ]

            processed_path = os.path.join(PROCESSED_FOLDER, "processed.csv")
            df_global.to_csv(processed_path, index=False)

            table = df_global.to_html(classes="table", index=False)
            columns = df_global.columns.tolist()

    return render_template(
        "index.html",
        table=table,
        columns=columns
    )


@app.route("/download")
def download():
    path = os.path.join(PROCESSED_FOLDER, "processed.csv")
    return send_file(path, as_attachment=True)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)