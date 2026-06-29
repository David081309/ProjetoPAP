import streamlit as st
from db import init_db, get_incomes, get_expenses, get_goals
from auth import init_session, login_user, register_user, sidebar_user
from utils import calculate_summary, monthly_savings, active_goal_info
from pages.Alertas import notification_bell

# ─────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────

st.set_page_config(
    page_title="MoneyPath",
    page_icon="💸",
    layout="wide",
    initial_sidebar_state="expanded"
)

def hide_sidebar_when_logged_out():
    st.markdown(
        """
        <style>
        [data-testid="stSidebar"] {
            display: none;
        }

        [data-testid="stSidebarCollapsedControl"] {
            display: none;
        }

        [data-testid="collapsedControl"] {
            display: none;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

# ─────────────────────────────────────────────
# INICIALIZAÇÃO
# ─────────────────────────────────────────────


init_db()
init_session()

if "auth_page" not in st.session_state:
    st.session_state.auth_page = "home"

if not st.session_state.get("logged_in", False):
    hide_sidebar_when_logged_out()


# ─────────────────────────────────────────────
# UTILIZADOR NÃO AUTENTICADO
# ─────────────────────────────────────────────

if not st.session_state.logged_in:

    # ─────────────────────────────────────────
    # PÁGINA INICIAL ANTES DO LOGIN
    # ─────────────────────────────────────────

    if st.session_state.auth_page == "home":

        st.title("💸 MoneyPath")

        st.caption(
            "Gestão orçamental e educação financeira para iniciantes."
        )

        st.write(
            """
            Bem-vindo ao MoneyPath, uma aplicação criada para ajudar iniciantesr
            a organizar melhor o seu dinheiro, controlar despesas, criar metas
            de poupança e aprender conceitos básicos de educação financeira.
            """
        )

        st.divider()

        # Pequenas caixas com as principais funcionalidades da aplicação

        col1, col2, col3 = st.columns(3)

        with col1:
            with st.container(border=True):
                st.markdown("### 📊 Registos")
                st.write(
                    "Controla receitas, despesas e movimentos recorrentes."
                )

        with col2:
            with st.container(border=True):
                st.markdown("### 🎯 Metas")
                st.write(
                    "Define objetivos de poupança e acompanha o teu progresso."
                )

        with col3:
            with st.container(border=True):
                st.markdown("### 📚 Educação")
                st.write(
                    "Aprende com vídeos e quizzes de educação financeira."
                )

        st.divider()

        # Botões principais para escolher entre login e registo

        col_login, col_registo = st.columns(2)

        with col_login:
            if st.button(
                "Entrar",
                use_container_width=True
            ):
                st.session_state.auth_page = "login"
                st.rerun()

        with col_registo:
            if st.button(
                "Criar conta",
                use_container_width=True
            ):
                st.session_state.auth_page = "registo"
                st.rerun()


    # ─────────────────────────────────────────
    # FORMULÁRIO DE LOGIN
    # ─────────────────────────────────────────

    elif st.session_state.auth_page == "login":

        st.title("💸 MoneyPath")

        st.subheader("Entrar na conta")

        with st.form("login_form"):

            username = st.text_input(
                "Nome do utilizador"
            )

            password = st.text_input(
                "Palavra-passe",
                type="password"
            )

            remember = st.checkbox(
                "Manter sessão iniciada"
            )

            login_btn = st.form_submit_button(
                "Entrar",
                use_container_width=True
            )

            if login_btn:

                success, message = login_user(
                    username,
                    password,
                    remember
                )

                if success:
                    st.success(message)
                    st.rerun()

                else:
                    st.error(message)

        st.divider()

        # Botões de navegação sem usar tabs

        col_voltar, col_criar = st.columns(2)

        with col_voltar:
            if st.button(
                "Voltar",
                use_container_width=True
            ):
                st.session_state.auth_page = "home"
                st.rerun()

        with col_criar:
            if st.button(
                "Criar conta",
                use_container_width=True
            ):
                st.session_state.auth_page = "registo"
                st.rerun()


    # ─────────────────────────────────────────
    # FORMULÁRIO DE REGISTO
    # ─────────────────────────────────────────

    elif st.session_state.auth_page == "registo":

        st.title("💸 MoneyPath")

        st.subheader("Criar nova conta")

        with st.form("register_form"):

            new_username = st.text_input(
                "Novo nome de utilizador"
            )

            new_email = st.text_input(
                "Email"
            )

            new_password = st.text_input(
                "Nova palavra-passe",
                type="password"
            )

            confirm_password = st.text_input(
                "Confirmar palavra-passe",
                type="password"
            )

            register_btn = st.form_submit_button(
                "Criar conta",
                use_container_width=True
            )

            if register_btn:

                success, message = register_user(
                    new_username,
                    new_email,
                    new_password,
                    confirm_password
                )

                if success:
                    st.success(message)

                    # Guarda temporariamente o email para aparecer
                    # preenchido na página de verificação

                    st.session_state.pending_verification_email = (
                        new_email.strip()
                    )

                    # Depois do registo, envia diretamente
                    # para a página onde o utilizador coloca o token

                    st.switch_page("pages/Verificacao.py")

                else:
                    st.error(message)

        st.divider()

        # Botões para voltar ou ir para o login

        col_voltar, col_login = st.columns(2)

        with col_voltar:
            if st.button(
                "Voltar",
                use_container_width=True
            ):
                st.session_state.auth_page = "home"
                st.rerun()

        with col_login:
            if st.button(
                "Já tenho conta",
                use_container_width=True
            ):
                st.session_state.auth_page = "login"
                st.rerun()


    st.stop()
# ─────────────────────────────────────────────
# UTILIZADOR AUTENTICADO
# ─────────────────────────────────────────────

else:

    sidebar_user()

    st.title("🏠 Início")

    st.write(
        f"Bem-vindo, {st.session_state.username}!"
    )

    st.info(
        "Usa a barra lateral para navegar pelas páginas da aplicação."
    )

title_col, bell_col = st.columns(

    [8,1],
    vertical_alignment="center"

)

with title_col:
    st.title("💸 MoneyPath")
    st.caption(
        "Gestão orçamental e educação financeira para jovens"
    )

with bell_col:
    notification_bell(
        st.session_state.user_id
    )

st.success(
    f"Sessão iniciada como "
    f"{st.session_state.username}"
)

# ─────────────────────────────────────────────
# CARREGAR DADOS DO UTILIZADOR
# ─────────────────────────────────────────────

user_id = st.session_state.user_id

incomes_df = get_incomes(user_id)

expenses_df = get_expenses(user_id)

goals_df = get_goals(user_id)

# ─────────────────────────────────────────────
# CÁLCULOS
# ─────────────────────────────────────────────

total_incomes, total_expenses, balance = calculate_summary(incomes_df, expenses_df)

month_save = monthly_savings(incomes_df, expenses_df)

if month_save is None:

    month_save = 0.0

goal_title, goal_percent = active_goal_info(goals_df)

# ─────────────────────────────────────────────
# CONTEÚDO PRIVADO
# ─────────────────────────────────────────────

with st.container():

    col1, col2 = st.columns([1.4, 1], gap="large")

    with col1:
        st.subheader("Controla melhor o teu dinheiro, passo a passo")

        st.write(
            "Esta aplicão ajuda-te a registar despesas e vencimentos, "
            "Acompanhar metas e aprender a tomar melhores "
            "Decisões financeiras."
        )

        c1, c2, c3 = st.columns(3)

        c1.metric("Saldo atual", f"{balance:.2f} €")

        c2.metric("Poupança do mês", f"{month_save:.2f} €")

        c3.metric("Meta ativa", f"{goal_percent}%")

    with col2:
        st.info(
            "Usa o menu lateral para aceder às diferentes  "
            "funcionalidades da aplicação."
        )

        if goal_title != "Sem meta":
            st.success(f"Meta atual {goal_title}.")
        else:
            st.warning("Ainda não tens uma meta de poupança.")

st.divider()

st.subheader("Áreas principais")

col1, col2, col3, col4 = st.columns(
    4,
    gap="large"
)

with col1:
    st.markdown("### 📊 Dashboard")
    st.write(
        "Consulta o resumo das receitas, despesas e saldo."
    )

with col2:
    st.markdown("### 💸 Registos")
    st.write(
        "Adiciona receitas e despesas."
    )

with col3:
    st.markdown("### 🎯 Metas")
    st.write(
        "Cria e acompanha objetivos de poupança."
    )

with col4:
    st.markdown("### 📚 Educação")
    st.write(
        "Aprende conceitos importantes de educação financeira."
    )
