"""
実際のbetting_recordsから回収率を算出
"""
import duckdb
import os
from recovery_rate_evaluation import (
    evaluate_recovery_rate,
    format_recovery_rate_report,
    get_evaluation_summary
)


def get_betting_records_summary():
    """betting_recordsテーブルのサマリーを取得"""
    db_path = "/home/keiba/work/data/keiba.duckdb"

    if not os.path.exists(db_path):
        print(f"データベースが見つかりません: {db_path}")
        return None

    conn = duckdb.connect(db_path, read_only=True)

    # テーブルのカラムを確認
    print("=" * 60)
    print("betting_records テーブル構造")
    print("=" * 60)
    columns = conn.execute("DESCRIBE betting_records").fetchall()
    for col in columns:
        print(f"  {col[0]:<30} {col[1]}")

    # サンプルデータ
    print("\n" + "=" * 60)
    print("サンプルデータ（最初の3件）")
    print("=" * 60)
    sample = conn.execute("SELECT * FROM betting_records LIMIT 3").fetchdf()
    print(sample.to_string())

    conn.close()


def calculate_overall_recovery_rate():
    """全体の回収率を計算"""
    db_path = "/home/keiba/work/data/keiba.duckdb"

    if not os.path.exists(db_path):
        print(f"データベースが見つかりません: {db_path}")
        return None

    conn = duckdb.connect(db_path, read_only=True)

    print("\n" + "=" * 60)
    print("全体の回収率計算")
    print("=" * 60)

    # 総投資額と総払戻額を計算
    # 正しいカラム名: bet_amount, payout
    query = """
    SELECT
        COUNT(*) as total_bets,
        SUM(bet_amount) as total_investment,
        SUM(payout) as total_payout,
        SUM(CASE WHEN payout > 0 THEN 1 ELSE 0 END) as hit_count,
        AVG(CASE WHEN payout > 0 THEN payout / NULLIF(bet_amount, 0) * 100 ELSE 0 END) as avg_hit_return_rate
    FROM betting_records
    WHERE bet_amount IS NOT NULL
    """

    try:
        result = conn.execute(query).fetchone()

        if result:
            total_bets = result[0]
            total_investment = result[1] or 0
            total_payout = result[2] or 0
            hit_count = result[3] or 0
            avg_hit_return = result[4] or 0

            print(f"\n📊 集計結果:")
            print(f"  総レース数: {total_bets:,}件")
            print(f"  総投資額: ¥{int(total_investment):,}")
            print(f"  総払戻額: ¥{int(total_payout):,}")
            print(f"  的中回数: {hit_count:,}回")
            print(f"  的中率: {hit_count/total_bets*100:.1f}%")

            if total_investment > 0:
                recovery_rate = (total_payout / total_investment) * 100
                profit_loss = total_payout - total_investment

                print(f"\n💰 収支:")
                print(f"  回収率: {recovery_rate:.2f}%")
                print(f"  損益: {'+' if profit_loss >= 0 else ''}¥{int(profit_loss):,}")

                # 評価
                evaluation = evaluate_recovery_rate(recovery_rate)
                print(f"\n{evaluation.emoji} 評価: {evaluation.label_ja}")
                print(f"  {evaluation.description}")

                # Markdownレポートを生成
                print("\n" + "=" * 60)
                print("Markdownレポート")
                print("=" * 60)
                report = format_recovery_rate_report(
                    rate=recovery_rate,
                    total_bet=int(total_investment),
                    total_return=int(total_payout)
                )
                print(report)

                # レポートをファイルに保存
                with open('/home/keiba/notes/recovery_rate_report.md', 'w', encoding='utf-8') as f:
                    f.write(f"# 過去のWorkflow実行結果 回収率レポート\n\n")
                    f.write(f"**集計期間**: 全期間\n")
                    f.write(f"**集計レース数**: {total_bets:,}件\n")
                    f.write(f"**的中回数**: {hit_count:,}回（的中率: {hit_count/total_bets*100:.1f}%）\n\n")
                    f.write(report)

                print("\n✓ レポートを保存: /home/keiba/notes/recovery_rate_report.md")

            return {
                'total_bets': total_bets,
                'total_investment': total_investment,
                'total_payout': total_payout,
                'hit_count': hit_count,
                'recovery_rate': recovery_rate if total_investment > 0 else 0,
            }

    except Exception as e:
        print(f"エラー: {e}")
        print("\n利用可能なカラムを確認します...")

        # 実際のカラム名を確認
        columns = conn.execute("DESCRIBE betting_records").fetchall()
        col_names = [col[0] for col in columns]
        print(f"カラム: {', '.join(col_names)}")

    finally:
        conn.close()

    return None


def calculate_by_bet_type():
    """券種別の回収率を計算"""
    db_path = "/home/keiba/work/data/keiba.duckdb"

    if not os.path.exists(db_path):
        return

    conn = duckdb.connect(db_path, read_only=True)

    print("\n" + "=" * 60)
    print("券種別の回収率")
    print("=" * 60)

    # bet_typeカラムがあるか確認
    columns = conn.execute("DESCRIBE betting_records").fetchall()
    col_names = [col[0] for col in columns]

    if 'ticket_type' in col_names:
        query = """
        SELECT
            ticket_type,
            COUNT(*) as bet_count,
            SUM(bet_amount) as total_investment,
            SUM(payout) as total_payout,
            SUM(payout) * 100.0 / NULLIF(SUM(bet_amount), 0) as recovery_rate
        FROM betting_records
        WHERE bet_amount IS NOT NULL
        GROUP BY ticket_type
        ORDER BY recovery_rate DESC
        """

        try:
            results = conn.execute(query).fetchall()

            if results:
                print("\n| 券種 | レース数 | 投資額 | 払戻額 | 回収率 | 評価 |")
                print("|------|----------|--------|--------|--------|------|")

                for row in results:
                    bet_type = row[0]
                    count = row[1]
                    investment = row[2] or 0
                    payout = row[3] or 0
                    rate = row[4] or 0

                    evaluation = evaluate_recovery_rate(rate)

                    print(f"| {bet_type} | {count:,}件 | ¥{int(investment):,} | ¥{int(payout):,} | {rate:.1f}% | {evaluation.emoji} {evaluation.label_ja} |")

        except Exception as e:
            print(f"券種別集計でエラー: {e}")

    conn.close()


if __name__ == "__main__":
    get_betting_records_summary()
    calculate_overall_recovery_rate()
    calculate_by_bet_type()
