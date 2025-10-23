"""
過去のworkflow実行結果から回収率を算出
"""
import duckdb
import os
from recovery_rate_evaluation import evaluate_recovery_rate, format_recovery_rate_report


def check_database_tables():
    """データベース内のテーブルを確認"""
    db_path = "/home/keiba/work/data/keiba.duckdb"

    if not os.path.exists(db_path):
        print(f"データベースが見つかりません: {db_path}")
        return

    conn = duckdb.connect(db_path, read_only=True)

    print("=" * 60)
    print("データベース内のテーブル")
    print("=" * 60)

    tables = conn.execute("SHOW TABLES;").fetchall()
    for table in tables:
        print(f"\n📊 {table[0]}")

        # レコード数を確認
        count = conn.execute(f"SELECT COUNT(*) FROM {table[0]}").fetchone()[0]
        print(f"   レコード数: {count:,}")

        # カラム情報を確認
        columns = conn.execute(f"DESCRIBE {table[0]}").fetchall()
        print("   カラム:")
        for col in columns[:5]:  # 最初の5カラムのみ表示
            print(f"     - {col[0]} ({col[1]})")
        if len(columns) > 5:
            print(f"     ... 他 {len(columns) - 5} カラム")

    conn.close()


def find_prediction_results():
    """予想結果に関連するテーブルを探す"""
    db_path = "/home/keiba/work/data/keiba.duckdb"

    if not os.path.exists(db_path):
        print(f"データベースが見つかりません: {db_path}")
        return

    conn = duckdb.connect(db_path, read_only=True)

    print("\n" + "=" * 60)
    print("予想結果関連のテーブルを検索")
    print("=" * 60)

    tables = conn.execute("SHOW TABLES;").fetchall()

    # 予想結果、払戻、的中などに関連するテーブルを探す
    keywords = ['prediction', 'result', 'payoff', 'return', 'bet', 'hit']

    for table in tables:
        table_name = table[0].lower()
        if any(keyword in table_name for keyword in keywords):
            print(f"\n✓ 見つかりました: {table[0]}")

            # サンプルデータを表示
            sample = conn.execute(f"SELECT * FROM {table[0]} LIMIT 3").fetchall()
            if sample:
                columns = conn.execute(f"DESCRIBE {table[0]}").fetchall()
                print(f"  サンプルデータ ({len(sample)}件):")
                for row in sample:
                    print(f"    {row[:5]}")  # 最初の5カラムのみ

    conn.close()


def calculate_recovery_rate_from_db():
    """データベースから回収率を計算"""
    db_path = "/home/keiba/work/data/keiba.duckdb"

    if not os.path.exists(db_path):
        print(f"データベースが見つかりません: {db_path}")
        return

    conn = duckdb.connect(db_path, read_only=True)

    print("\n" + "=" * 60)
    print("回収率の計算")
    print("=" * 60)

    # テーブルを確認して、払戻データがあるか探す
    tables = conn.execute("SHOW TABLES;").fetchall()

    # よくあるテーブル名のパターンを試す
    possible_tables = [
        'race_results',
        'payoff',
        'returns',
        'betting_results',
        'predictions_results',
    ]

    for table_name in possible_tables:
        try:
            # テーブルが存在するか確認
            exists = conn.execute(
                f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table_name}'"
            ).fetchall()

            if not exists:
                # DuckDBの場合
                exists = any(t[0] == table_name for t in tables)

            if exists:
                print(f"\n✓ {table_name} テーブルを発見")
                # カラム情報
                columns = conn.execute(f"DESCRIBE {table_name}").fetchall()
                col_names = [col[0] for col in columns]
                print(f"  カラム: {', '.join(col_names[:10])}")

        except Exception as e:
            continue

    conn.close()


if __name__ == "__main__":
    check_database_tables()
    find_prediction_results()
    calculate_recovery_rate_from_db()
