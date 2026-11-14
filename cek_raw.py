with open('UpdatedResumeDataSet.csv', 'r', encoding='utf-8', errors='ignore') as f:
    print("=== 5 BARIS PERTAMA (RAW TEXT) ===")
    for i in range(5):
        print(repr(f.readline()))