import uuid
import pandas as pd
import streamlit as st
from config.settings import APP_TITLE, MAX_IMAGE_MB, SUPPORTED_IMAGE_TYPES 
from config.settings import DEFAULT_CURRENCY, GROQ_TEXT_MODEL, GROQ_VISION_MODEL
from services.receipt_service import extract_expense_from_image
#from services.expense_service import extract_expense_from_text, process_expense_request
from services.expense_service import process_expense_request
from services.cost_tracker import CostTracker
from storage.ledger import ExpenseLedger
from utils.image_utils import validate_and_encode_image
from utils.validators import validate_expense

st.set_page_config(page_title=APP_TITLE,page_icon="🧾",layout="wide")
st.title("🧾 Simple Receipt & Expense Assistant")
#st.caption("Extract, review and organize expenses from receipt images or natural-language text.")
ledger, tracker = ExpenseLedger(), CostTracker(model=GROQ_TEXT_MODEL)

if "latest_records" not in st.session_state: st.session_state.latest_records = None
if "latest_source" not in st.session_state: st.session_state.latest_source = None

with st.sidebar:
    st.header("Expense Assistant")
    st.write("Upload a receipt or extract the expense ans save it.")
    st.metric("Saved expenses",len(ledger.read_all()))
    summary = tracker.get_summary()
    st.metric("API plan", "Free Tier")
    st.metric("Total tokens",summary["total_tokens"])
    #st.caption(f"Text model: {GROQ_TEXT_MODEL}")
    #st.caption(f"Vision model: {GROQ_VISION_MODEL or 'Not configured'}")

tab_image,tab_usage = st.tabs(["Receipt / Invoice","API Usage"])

with tab_image:
    uploaded = st.file_uploader("Upload receipt or invoice",type=[x.lstrip(".") for x in SUPPORTED_IMAGE_TYPES],help=f"Maximum size: {MAX_IMAGE_MB} MB")
    if uploaded:
        st.image(uploaded,caption="Uploaded document",width=420)
        if st.button("Extract expense details",type="primary",key="extract_receipt"):
            try:
                encoded,mime = validate_and_encode_image(uploaded.getvalue(),uploaded.name,uploaded.type,MAX_IMAGE_MB)
                with st.spinner("Analyzing receipt..."):
                    batch,usage = extract_expense_from_image(encoded,mime)
                tracker.record(str(uuid.uuid4()),"image_extraction",usage)
                st.session_state.latest_records = [x.model_dump(mode="json") for x in batch.expenses]
                st.session_state.latest_source = "receipt"
                st.success(f"Identified {len(batch.expenses)} expense record(s). Review below.")
            except Exception as exc: st.error(f"Could not process receipt: {exc}")



if st.session_state.latest_records:
    st.divider()
    st.subheader("Review extracted expenses")
    st.caption("Edit the records if needed. Expenses are saved only after you click Save.")

    rows = []

    for item in st.session_state.latest_records:
        rows.append({
            "Merchant / Recipient": item.get("merchant") or "",
            "Amount": float(item.get("amount") or 0),
            "Currency": item.get("currency") or DEFAULT_CURRENCY,
            "Category": item.get("category") or "",
            "Date": item.get("expense_date") or "",
            "Payment Method": item.get("payment_method") or "",
            "Tax": float(item.get("tax") or 0),
            "Description": item.get("description") or ""
        })

    edited = st.data_editor(
        pd.DataFrame(rows),
        use_container_width=True,
        hide_index=True,
        num_rows="fixed",
        key=f"expense_editor_{st.session_state.latest_source}",
        column_config={
            "Amount": st.column_config.NumberColumn(
                min_value=0.01,
                format="%.2f"
            ),
            "Tax": st.column_config.NumberColumn(
                min_value=0.0,
                format="%.2f"
            ),
            "Date": st.column_config.TextColumn(
                help="YYYY-MM-DD or blank."
            )
        }
    )

    # Calculate total expenses using the edited values
    total_expense = pd.to_numeric(
        edited["Amount"], errors="coerce"
    ).fillna(0).sum()

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Number of expenses", len(edited))

    with col2:
        st.metric(
            "Total Expenses",
            f"{edited['Currency'].iloc[0]} {total_expense:,.2f}"
            if not edited.empty
            else f"{DEFAULT_CURRENCY} 0.00"
        )

    if st.button(
        "Save all expenses to ledger",
        type="primary",
        key="save_batch"
    ):
        try:
            validated = []

            for index, row in edited.iterrows():
                data = {
                    "merchant": str(row["Merchant / Recipient"]).strip() or None,
                    "amount": float(row["Amount"]),
                    "currency": str(row["Currency"]).strip().upper(),
                    "category": str(row["Category"]).strip() or None,
                    "expense_date": str(row["Date"]).strip() or None,
                    "payment_method": str(row["Payment Method"]).strip() or None,
                    "tax": float(row["Tax"]) if float(row["Tax"] or 0) > 0 else None,
                    "description": str(row["Description"]).strip() or None,
                    "source": st.session_state.latest_source
                }

                try:
                    validated.append(validate_expense(data))
                except Exception as exc:
                    raise ValueError(f"Correct row {index+1}: {exc}") from exc

            for expense in validated:
                process_expense_request(
                    action="log_expense",
                    expense=expense,
                    ledger=ledger
                )

            st.success(f"Saved {len(validated)} expense(s).")

            st.session_state.latest_records = None
            st.session_state.latest_source = None

            st.rerun()

        except Exception as exc:
            st.error(f"Could not save expenses: {exc}")


with tab_usage:
    summary = tracker.get_summary()
    st.subheader("API usage summary")
    a,b,c = st.columns(3)
    a.metric("Input tokens",summary["input_tokens"]); b.metric("Output tokens",summary["output_tokens"]); c.metric("Total tokens",summary["total_tokens"])
    st.metric("Actual API Cost (USD)",f"${summary['actual_api_cost_usd']:.2f}")
    st.caption("Free-tier usage. Actual charges are $0.00 while usage remains within the free-tier allowance.")
    history = tracker.read_all()
    if history: st.dataframe(pd.DataFrame(history),use_container_width=True,hide_index=True)
    else: st.info("Token usage will appear here after API requests.")
