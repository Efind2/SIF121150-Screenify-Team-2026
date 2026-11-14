import pandas as pd


df = pd.read_csv('UpdatedResumeDataSet.csv', on_bad_lines='skip', engine='python')

df.columns = ['Category', 'Resume']

df_java = df[df['Category'].astype(str).str.contains('Java Developer', case=False, na=False)].head(3)

print("=== DATA 3 JAVA DEVELOPER PERTAMA ===")
for index, row in df_java.iterrows():
    print(f"\n[Baris {index}]")
    print(f"Kategori : {row['Category']}")
    isi_resume = str(row['Resume'])
    print(f"Isi Teks : {isi_resume[:100]}...")