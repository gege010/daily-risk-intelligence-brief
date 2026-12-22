import pandas as pd


def compare():
    a,b = [pd.read_csv(f"data/{name}.csv").set_index("id").sort_index() for name in ("first","second")]
    for d in (a,b):
        if list(d.index)!=list(range(50)) or not d.kategori.isin(list("EMSGTL")).all() or not d.dampak.isin(range(1,6)).all():
            raise ValueError("Periksa 50 label")
    print("Kecocokan", (a==b).sum().to_dict(), "dari 50")
    print("Selisih absolut rata-rata", (a.dampak-b.dampak).abs().mean())


if __name__=="__main__":
    compare()
