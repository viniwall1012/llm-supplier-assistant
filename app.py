import streamlit as st
from agent import run_agent

st.set_page_config(page_title="FreshMart Supplier Assistant")
st.title("FreshMart Supplier Assistant")
st.caption("Checks your invoices and answers from the supplier handbook, with citations.")

# Chat history survives between messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show past messages
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if "sources" in m:
            st.caption("Tools used: " + (", ".join(m["sources"]) if m["sources"] else "none"))

# New question
if question := st.chat_input("Ask about an invoice, payments, chargebacks..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Checking invoices and the handbook..."):
            ans, trace = run_agent(question)
        st.markdown(ans)
        st.caption("Tools used: " + (", ".join(trace) if trace else "none"))

    st.session_state.messages.append({"role": "assistant", "content": ans, "sources": trace})