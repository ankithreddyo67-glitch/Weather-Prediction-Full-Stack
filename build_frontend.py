from pathlib import Path

ROOT = Path(__file__).resolve().parent
ASSETS = {
    'index.html': [
        'src/html/head.html',
        'src/html/hero.html',
        'src/html/observation.html',
        'src/html/training-data.html',
        'src/html/results.html',
        'src/html/history.html',
        'src/html/scripts.html',
    ],
    'styles.css': [
        'src/css/base.css',
        'src/css/layout.css',
        'src/css/metrics.css',
        'src/css/forms.css',
        'src/css/tables-and-chart.css',
        'src/css/responsive.css',
    ],
    'app.js': [
        'src/js/state.js',
        'src/js/forecast.js',
        'src/js/dashboard.js',
        'src/js/upload.js',
        'src/js/download.js',
        'src/js/bootstrap.js',
    ],
    'api.js': [
        'src/js/request.js',
        'src/js/history.js',
    ],
    'csv.js': [
        'src/js/csv.js',
    ],
    'evaluation.js': [
        'src/js/evaluation.js',
    ],
}


def build():
    output = ROOT / "web"
    output.mkdir(exist_ok=True)
    for name, parts in ASSETS.items():
        contents = "".join((ROOT / part).read_text(encoding="utf-8") for part in parts)
        (output / name).write_text(contents, encoding="utf-8")
    print(f"Built {len(ASSETS)} files in {output}")


if __name__ == "__main__":
    build()
