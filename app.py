import streamlit as st
from agent import run_agent

st.set_page_config(page_title="FreshMart Supplier Assistant")
st.title("FreshMart Supplier Assistant")
st.caption("Answers from the supplier handbook, with section citations.")

# Chat history survives between messages
if "messages" not in st.session_state:
    st.session_state.messages = []

# Show past messages
for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])
        if "sources" in m:
            st.caption("Retrieved: " + ", ".join(m["sources"]))

# New question
if question := st.chat_input("Ask about payments, invoices, chargebacks..."):
    st.session_state.messages.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    with st.chat_message("assistant"):
        with st.spinner("Searching the handbook..."):
	ans, trace = run_agent(question)
        st.markdown(ans)
        st.caption("Tools used: " + (", ".join(trace) if trace else "none"))

           st.session_state.messages.append({"role": "assistant", "content": ans, "sources": trace})