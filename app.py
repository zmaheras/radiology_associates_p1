import pandas as pd
import streamlit as st
from logic import decide, detect_details, review
from document import make_document

st.set_page_config(page_title='RADA Project Decision Agent', page_icon='📋', layout='wide')
st.markdown('''<style>.block-container{max-width:1250px;padding-top:2rem}.corner-title{background:#29427f;color:white;text-align:center;padding:.5rem;border-radius:4px;font-weight:700} div[data-testid="stVerticalBlockBorderWrapper"]{background:#fff}</style>''',unsafe_allow_html=True)
st.caption('RADIOLOGY ASSOCIATES · PHASE 1 PROTOTYPE')
st.title('Project Decision Agent')
st.write('Describe your project to get an A3 or 4 Corner Chart recommendation. If a 4 Corner Chart fits, complete the chart and run a quality check.')

if 'reviewed' not in st.session_state: st.session_state.reviewed=False
if 'decision' not in st.session_state: st.session_state.decision=None
if 'quality' not in st.session_state: st.session_state.quality=None

def clear_project():
    for key in list(st.session_state): del st.session_state[key]

st.header('01 · Describe your project')
prompt=st.text_area('Project prompt',key='prompt',height=130,help='Describe the problem, desired outcome, departments, expected duration, and whether the scope is clear and limited. Avoid patient-identifying details.',placeholder='Example: Our scheduling team will spend three weeks improving appointment reminders to reduce missed appointments.')
a,b=st.columns([1,5])
if a.button('Review project',type='primary'):
    if not prompt.strip(): st.error('Please describe your project first.')
    else:
        st.session_state.reviewed=True; st.session_state.decision=None; st.session_state.quality=None
        st.session_state['department'],st.session_state['duration']=detect_details(prompt)
b.button('Start over',on_click=clear_project)

if st.session_state.reviewed:
    st.header('02 · Confirm decision details')
    st.caption('Review the recognized details and correct them if needed.')
    c1,c2=st.columns(2)
    departments=c1.selectbox('Department quantity',['Select an answer','Single department','More than 1 department'],key='department')
    duration=c2.selectbox('Expected duration',['Select an answer','Less than 4 weeks','More than 4 weeks','Exactly 4 weeks'],key='duration')
    if st.button('Get decision',type='primary'):
        try:
            st.session_state.decision=decide(prompt,departments,duration)
            st.session_state.decision_inputs=(prompt,departments,duration)
            st.session_state.quality=None
        except ValueError as e: st.error(str(e))
    if st.session_state.decision and st.session_state.get('decision_inputs') != (prompt,departments,duration):
        st.session_state.decision=None; st.session_state.quality=None
        st.info('Decision details changed. Select Get decision to update the recommendation.')

if st.session_state.decision:
    choice, reason=st.session_state.decision
    st.header('03 · Recommendation')
    st.success(f'Decision: {choice}\n\n{reason}')
    if choice=='4 Corner Chart':
        st.header('04 · Build your 4 Corner Chart')
        st.caption('Complete the four corners, then run the quality check. Use the information icons for guidance.')
        name=st.text_input('Project name',key='project_name',placeholder='Give this project a short name')
        st.subheader('FOUR CORNER CHART TEMPLATE')
        left,right=st.columns(2)
        with left:
            with st.container(border=True):
                st.markdown('<div class="corner-title">Problem / Goals &amp; Objectives</div>',unsafe_allow_html=True)
                problem=st.text_area('Problem Statement',key='problem',help='Describe the current problem and its impact.')
                goals=st.text_area('Goals and Objectives (Quantified)',key='goals',help='State the desired change, a measurable target and a deadline where applicable.')
        with right:
            with st.container(border=True):
                st.markdown('<div class="corner-title">Critical Issues / Deliverables</div>',unsafe_allow_html=True)
                issues=st.text_area('Critical Issues',key='issues',help='Describe risks, barriers, constraints or dependencies; say none known if appropriate.')
                deliverables=st.text_area('Deliverables',key='deliverables',help='List the tangible outputs the project will produce.')
        left,right=st.columns(2)
        with left:
            with st.container(border=True):
                st.markdown('<div class="corner-title">Plan</div>',unsafe_allow_html=True)
                st.caption('Enter each task, dates, owner, and status. Use the table controls to add rows.')
                if 'plan_seed' not in st.session_state:
                    st.session_state.plan_seed=pd.DataFrame({'Task':['']*6,'Start Date':pd.to_datetime([None]*6),'Due Date':pd.to_datetime([None]*6),'Who':['']*6,'Status R/Y/G':['']*6})
                edited=st.data_editor(st.session_state.plan_seed,key='plan_editor',num_rows='dynamic',hide_index=True,use_container_width=True,column_config={
                    'Task':st.column_config.TextColumn('Task',help='Action to complete',width='medium'),
                    'Start Date':st.column_config.DateColumn('Start Date',format='YYYY-MM-DD'),
                    'Due Date':st.column_config.DateColumn('Due Date',format='YYYY-MM-DD'),
                    'Who':st.column_config.TextColumn('Who'),
                    'Status R/Y/G':st.column_config.SelectboxColumn('Status R/Y/G',options=['','R','Y','G'],help='R = red, Y = yellow, G = green')})
        with right:
            with st.container(border=True):
                st.markdown('<div class="corner-title">Accomplishments / Next Steps</div>',unsafe_allow_html=True)
                accomplishments=st.text_area('Accomplishments',key='accomplishments',help='Describe completed work, or note that work has not started.')
                next_steps=st.text_area('Next Steps',key='next_steps',help='Describe the next actions, owners and timing.')
        chart={'problem':problem,'goals':goals,'issues':issues,'deliverables':deliverables,'accomplishments':accomplishments,'next_steps':next_steps}
        plan=edited.to_dict('records')
        snapshot=repr((chart,plan))
        if st.button('Submit for quality check',type='primary'):
            st.session_state.quality=review(chart,plan); st.session_state.quality_snapshot=snapshot
        if st.session_state.quality and st.session_state.get('quality_snapshot')==snapshot:
            score,findings=st.session_state.quality
            st.subheader(f'Quality score: {score} / 100')
            st.caption('Automated language and completeness screening. This is an aid, not verification of accuracy, relevance, necessity, feasibility or full SMART compliance.')
            if findings:
                for corner,message in findings: st.write(f'**{corner}:** {message}')
            else: st.write('No specific issues were detected by the automated checks. Review the chart for accuracy and feasibility.')
        st.download_button('Export to Word (.docx)',data=make_document(name,chart,plan),file_name='RADA_4_Corner_Chart.docx',mime='application/vnd.openxmlformats-officedocument.wordprocessingml.document')
        st.caption('The Word document contains the chart only. Review it and place it in the appropriate folder.')
