import streamlit as st
import pandas as pd

# --- 事前定義データ ---
# 一般的なプレートの培養面積 (cm2/well)
PLATE_AREAS = {
    "6ウェル": 9.6,
    "12ウェル": 3.8,
    "24ウェル": 1.9,
    "48ウェル": 1.0,
    "96ウェル": 0.32,
    "カスタム": None  # ユーザーが手動で入力
}

# --- 計算ロジックを関数化 ---
def calculate_master_mix(final_density, culture_area, susp_conc, culture_volume, n_well, extra):
    """
    マスターミックスの各液量を計算する関数
    
    戻り値:
        計算結果の辞書、またはエラーメッセージの文字列
    """
    # 入力値のチェック
    if susp_conc <= 0:
        return "エラー: 細胞懸濁液濃度は0より大きい値を入力してください。"
    if culture_area <= 0:
        return "エラー: 培養面積は0より大きい値を入力してください。"

    # 1. 1ウェルあたりの目的細胞数 (cells/well)
    final_n_cell = final_density * culture_area

    # 2. 1ウェルに必要な細胞懸濁液の量 (mL/well)
    # ユーザー入力は「x10^4 cells/mL」なので、10**4 を掛けて実際の濃度に戻す
    actual_susp_conc = susp_conc * (10**4)
    susp_volume_per_well = final_n_cell / actual_susp_conc

    # 3. 1ウェルに追加する培地の量 (mL/well)
    add_volume_per_well = culture_volume - susp_volume_per_well

    # 液量のエラーチェック
    if add_volume_per_well < 0:
        return (f"エラー: 必要な細胞懸濁液量 ({susp_volume_per_well*1000:.1f} μL) が、"
                f"ウェル当たりの総液量 ({culture_volume*1000:.1f} μL) を超えています。")

    # 4. マスターミックスに必要な総量 (mL)
    total_wells = n_well + extra
    master_susp = total_wells * susp_volume_per_well
    master_add = total_wells * add_volume_per_well
    total_volume = master_susp + master_add
    
    # 計算結果を辞書として返す
    results = {
        "master_susp": master_susp,
        "master_add": master_add,
        "total_volume": total_volume,
        "total_wells": total_wells,
        "susp_volume_per_well": susp_volume_per_well,
        "add_volume_per_well": add_volume_per_well
    }
    return results

# --- Streamlit UI の構築 ---

st.set_page_config(layout="wide") # 横幅を広く使う設定
st.title("細胞播種 マスターミックス計算アプリ 🧪")
st.write("細胞播種に必要なマスターミックスの量を計算します。左のサイドバーに条件を入力してください。")

# --- サイドバー (入力部分) ---
st.sidebar.header("計算条件の入力")

# プレート選択
plate_type = st.sidebar.selectbox(
    "1. プレートの種類を選択",
    options=list(PLATE_AREAS.keys()),
    index=4 # デフォルトを96ウェルに設定
)

# 培養面積
# プレート選択に応じて面積を自動入力 or 手動入力
if plate_type == "カスタム":
    culture_area = st.sidebar.number_input(
        "培養面積 (cm²/well)",
        min_value=0.0, value=0.32, step=0.1, format="%.2f"
    )
else:
    culture_area = PLATE_AREAS[plate_type]
    st.sidebar.metric("培養面積", f"{culture_area} cm²/well")

final_density = st.sidebar.number_input("2. 目標細胞密度 (cells/cm²)", min_value=0, value=10000, step=1000)
susp_conc = st.sidebar.number_input("3. 細胞懸濁液の濃度 (×10⁴ cells/mL)", min_value=0.0, value=50.0, step=1.0, format="%.1f")
culture_volume = st.sidebar.number_input("4. ウェル当たりの総液量 (mL)", min_value=0.0, value=0.1, step=0.01, format="%.3f")
n_well = st.sidebar.number_input("5. 必要ウェル数", min_value=1, value=8, step=1)
extra = st.sidebar.number_input("6. 予備 (ウェル数換算)", min_value=0, value=1, step=1)


# --- メイン画面 (結果表示部分) ---
st.markdown("---")
# 計算実行
results = calculate_master_mix(final_density, culture_area, susp_conc, culture_volume, n_well, extra)

# 結果の表示 (エラーがない場合)
if isinstance(results, dict): # 戻り値が辞書（正常）かチェック
    
    # --- マスターミックスの総量表示 ---
    st.header("1. マスターミックスの総量")
    st.info(f"**合計 {results['total_wells']} ウェル分** のマスターミックスを作成します。")

    col1, col2, col3 = st.columns(3)
    col1.metric("✅ 細胞懸濁液", f"{results['master_susp'] * 1000:,.2f} μL", f"({results['master_susp']:.3f} mL)")
    col2.metric("✅ 追加する培地", f"{results['master_add'] * 1000:,.2f} μL", f"({results['master_add']:.3f} mL)")
    col3.metric("🟰 合計液量", f"{results['total_volume'] * 1000:,.2f} μL", f"({results['total_volume']:.3f} mL)")

    st.markdown("<br>", unsafe_allow_html=True) # 少しスペースを空ける

    # --- 1ウェルあたりの量表示 ---
    st.header("2. 1ウェルあたりの詳細")
    
    col4, col5 = st.columns(2)
    col4.metric(" suspended cells / well", f"{results['susp_volume_per_well'] * 1000:,.2f} μL")
    col5.metric(" medium / well", f"{results['add_volume_per_well'] * 1000:,.2f} μL")


# エラーがある場合の表示
else:
    st.error(results)

st.markdown("---")