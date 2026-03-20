"""
添加交易标签页
"""

import streamlit as st
from datetime import date

class AddTab:
    """添加交易标签页"""
    
    def __init__(self, system, utils, config):
        self.system = system
        self.utils = utils
        self.config = config
    
    def render(self):
        """渲染添加标签页"""
        st.markdown("<h4>添加交易记录</h4>", unsafe_allow_html=True)

        with st.form("add_trade_form"):
            col1, col2 = st.columns(2)

            with col1:
                trade_date = st.date_input("交易日期", value=date.today())
                trade_time = st.text_input("交易时间", placeholder="09:30:00")
                stock_code = st.text_input("股票代码", placeholder="例如：000001")
                stock_name = st.text_input("股票名称", placeholder="例如：平安银行")
                action = st.selectbox("操作类型", ["BUY", "SELL"])
            
            with col2:
                quantity = st.number_input("数量", min_value=1, value=100)
                price = st.number_input("价格", min_value=0.01, value=10.0, format="%.2f")
                reason = st.text_area("操作原因", placeholder="请输入操作原因...")
                notes = st.text_area("备注", placeholder="可选备注...")
            
            submitted = st.form_submit_button("添加交易记录", type="primary")
            
            if submitted:
                if not stock_code or not stock_name:
                    st.error("请填写股票代码和名称")
                else:
                    trade_data = {
                        'trade_date': trade_date.isoformat(),
                        'trade_time': trade_time,
                        'stock_code': stock_code,
                        'stock_name': stock_name,
                        'action': action,
                        'quantity': int(quantity),
                        'price': float(price),
                        'reason': reason,
                        'notes': notes
                    }
                    
                    try:
                        success = self.system.add_trade(trade_data)
                        if success:
                            st.success("交易记录添加成功！")
                            st.rerun()
                        else:
                            st.error("添加失败，可能已存在相同记录")
                    except Exception as e:
                        st.error(f"添加失败: {str(e)}")
