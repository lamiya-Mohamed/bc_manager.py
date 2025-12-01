# app.py
import streamlit as st
from dataclasses import dataclass, field
from typing import List

st.set_page_config(page_title="نظام إدارة المخاطر (BC) - Demo", layout="wide")

# -------------------------
# تعريف الكلاسات البسيطة
# -------------------------
@dataclass
class ActionPlan:
    plan_id: int
    description: str
    responsible: str
    completed: bool = False

    def mark_complete(self):
        self.completed = True

@dataclass
class Risk:
    danger_id: int
    name: str
    description: str
    probability: float  # 1..100
    impact: float       # 1..100
    state: str = "Open"
    owner: str = "غير محدد"
    action_plans: List[ActionPlan] = field(default_factory=list)
    score: float = 0.0

    def calculate_score(self):
        # صيغة بسيطة: (probability * impact) / 10 — يمكنك تعديلها لاحقًا
        try:
            self.score = (self.probability * self.impact) / 10
        except Exception:
            self.score = 0.0
        return self.score

    def severity_level(self):
        s = self.score
        if s >= 80:
            return "عالية جدًا"
        elif s >= 50:
            return "عالية"
        elif s >= 20:
            return "متوسطة"
        else:
            return "منخفضة"

# -------------------------
# تهيئة session_state
# -------------------------
if "risks" not in st.session_state:
    st.session_state.risks = []
if "next_risk_id" not in st.session_state:
    st.session_state.next_risk_id = 1
if "next_plan_id" not in st.session_state:
    st.session_state.next_plan_id = 1

# -------------------------
# وظائف مساعدة
# -------------------------
def add_risk(name, description, probability, impact, owner, state):
    rid = st.session_state.next_risk_id
    r = Risk(danger_id=rid, name=name, description=description,
             probability=probability, impact=impact, state=state, owner=owner)
    r.calculate_score()
    st.session_state.risks.append(r)
    st.session_state.next_risk_id += 1
    st.success(f"تمت إضافة الخطر #{r.danger_id} بنجاح")

def add_action_plan_to_risk(risk_id, description, responsible):
    plan_id = st.session_state.next_plan_id
    plan = ActionPlan(plan_id=plan_id, description=description, responsible=responsible)
    for r in st.session_state.risks:
        if r.danger_id == risk_id:
            r.action_plans.append(plan)
            st.session_state.next_plan_id += 1
            st.success(f"تمت إضافة خطة #{plan.plan_id} للخطر #{risk_id}")
            return
    st.error("لم يتم العثور على الخطر لإضافة الخطة")

def find_risk(risk_id):
    for r in st.session_state.risks:
        if r.danger_id == risk_id:
            return r
    return None

def sort_risks_desc():
    st.session_state.risks.sort(key=lambda x: x.score, reverse=True)

# -------------------------
# واجهة المستخدم
# -------------------------
st.title("نظام إدارة المخاطر - نسخة تجريبية (Streamlit)")
st.markdown("تطبيق بسيط لإضافة المخاطر، حساب الدرجة، وإدارة خطط الإجراء. مناسب كـ demo لعرض المهارات الخاصة بك.")

# Layout: form on left, list on right
col1, col2 = st.columns([1, 2])

with col1:
    st.header("أضف خطر جديد")
    with st.form("form_add_risk"):
        name = st.text_input("اسم الخطر", placeholder="مثال: اختراق بيانات")
        description = st.text_area("وصف الخطر", placeholder="اكتب وصفًا مختصرًا للخطر")
        probability = st.number_input("الاحتمالية (1 - 100)", min_value=1.0, max_value=100.0, value=50.0)
        impact = st.number_input("التأثير (1 - 100)", min_value=1.0, max_value=100.0, value=50.0)
        owner = st.text_input("المالك/المسؤول (الاسم)", value="غير محدد")
        state = st.selectbox("الحالة", ["Open", "Closed", "Hidden"])
        submitted = st.form_submit_button("أضف الخطر")
        if submitted:
            if not name:
                st.error("أدخل اسمًا للخطر")
            else:
                add_risk(name, description, probability, impact, owner, state)

    st.markdown("---")
    st.header("أضف خطة لخطر موجود")
    with st.form("form_add_plan"):
        if st.session_state.risks:
            risk_choices = {f"#{r.danger_id} - {r.name}": r.danger_id for r in st.session_state.risks}
            choice = st.selectbox("اختر الخطر", list(risk_choices.keys()))
            selected_id = risk_choices[choice]
            plan_desc = st.text_input("وصف الخطة", placeholder="مثال: تفعيل النسخ الاحتياطي")
            plan_resp = st.text_input("المسؤول عن الخطة", value="غير محدد")
            plan_sub = st.form_submit_button("أضف الخطة")
            if plan_sub:
                if not plan_desc:
                    st.error("أدخل وصفًا للخطة")
                else:
                    add_action_plan_to_risk(selected_id, plan_desc, plan_resp)
        else:
            st.info("أضف خطرًا أولًا ثم يمكنك إضافة خطة له")

with col2:
    st.header("قائمة المخاطر")
    sort_btn = st.button("فرز المخاطر حسب الدرجة (تنازلي)")
    if sort_btn:
        sort_risks_desc()
        st.success("تم الفرز")

    if not st.session_state.risks:
        st.info("لا توجد مخاطر حتى الآن. أضف أول خطر من العمود الأيسر.")
    else:
        # Compact list with expanders
        for r in st.session_state.risks:
            with st.expander(f"#{r.danger_id} - {r.name} | الدرجة: {r.score:.1f} | {r.severity_level()}"):
                st.write(f"**الوصف:** {r.description}")
                st.write(f"**الاحتمالية:** {r.probability}  |  **التأثير:** {r.impact}")
                st.write(f"**الحالة:** {r.state}  |  **المالك:** {r.owner}")
                st.write(f"**الدرجة (Score):** {r.score:.1f}  |  **المستوى:** {r.severity_level()}")
                # Action plans
                st.subheader("خطط الإجراء")
                if r.action_plans:
                    for p in r.action_plans:
                        cols = st.columns([3, 1, 1])
                        with cols[0]:
                            st.write(f"خطة #{p.plan_id}: {p.description} (المسؤول: {p.responsible})")
                        with cols[1]:
                            st.write(f"مكتملة؟ {p.completed}")
                        with cols[2]:
                            if not p.completed:
                                if st.button(f"علّم كمكتملة #{p.plan_id}", key=f"complete_{r.danger_id}_{p.plan_id}"):
                                    p.mark_complete()
                                    st.experimental_rerun()
                else:
                    st.write("لا توجد خطط مرتبطة بهذا الخطر.")

                st.markdown("---")
                # Small inline form to add action plan directly in the expander
                with st.form(f"inline_plan_form_{r.danger_id}"):
                    new_plan_desc = st.text_input("وصف الخطة الجديدة", key=f"pd_{r.danger_id}")
                    new_plan_resp = st.text_input("المسؤول عن الخطة", value="غير محدد", key=f"pr_{r.danger_id}")
                    addp = st.form_submit_button("أضف خطة هنا")
                    if addp:
                        if not new_plan_desc:
                            st.error("أدخل وصفًا للخطة")
                        else:
                            add_action_plan_to_risk(r.danger_id, new_plan_desc, new_plan_resp)
                            st.experimental_rerun()

# Footer
st.markdown("---")
st.caption("تم تطوير هذا الـ Demo بواسطة مساعد تعليمى — مناسب للعرض كـ مشروع بسيط في محفظتك.")
