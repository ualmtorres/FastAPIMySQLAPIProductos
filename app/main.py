import os

import requests
import streamlit as st

API_URL = os.environ.get("API_URL", "http://python:8000")

st.set_page_config(page_title="Gestión de Productos", layout="wide")

# ── Helpers API ────────────────────────────────────────────────────────────────

def api_get(path, params=None):
    r = requests.get(f"{API_URL}{path}", params=params, timeout=5)
    r.raise_for_status()
    return r.json()

def api_post(path, data):
    r = requests.post(f"{API_URL}{path}", json=data, timeout=5)
    r.raise_for_status()
    return r.json()

def api_put(path, data):
    r = requests.put(f"{API_URL}{path}", json=data, timeout=5)
    r.raise_for_status()
    return r.json()

def api_delete(path):
    r = requests.delete(f"{API_URL}{path}", timeout=5)
    r.raise_for_status()  # 204 No Content: no body to parse

# ── Data helpers ───────────────────────────────────────────────────────────────

def flatten_categories(tree: list, depth: int = 0) -> list:
    """Flatten a category tree into an ordered list preserving hierarchy."""
    result = []
    for cat in tree:
        result.append({**cat, "_depth": depth})
        if cat.get("children"):
            result.extend(flatten_categories(cat["children"], depth + 1))
    return result

def get_categories_flat() -> list:
    return flatten_categories(api_get("/categories/"))

def cat_label(cat: dict) -> str:
    indent = "\u00a0\u00a0" * cat.get("_depth", 0)
    return f"{indent}{cat['name']} (id={cat['id']})"

def get_users() -> list:
    return api_get("/users/")

def get_products(name=None, category_id=None, page=1, page_size=20) -> list:
    params: dict = {"page": page, "pageSize": page_size}
    if name:
        params["name"] = name
    if category_id is not None:
        params["categoryId"] = category_id
    return api_get("/products/", params=params)

def get_reviews(product_id=None, user_id=None, page=1, page_size=20) -> list:
    params: dict = {"page": page, "pageSize": page_size}
    if product_id is not None:
        params["productId"] = product_id
    if user_id is not None:
        params["userId"] = user_id
    return api_get("/reviews/", params=params)

PAGE_SIZE = 20

# ── Navegación ─────────────────────────────────────────────────────────────────

st.sidebar.title("Menú")
page = st.sidebar.radio("Ir a", ["Categorías", "Productos", "Usuarios", "Reseñas"])

# ── Página: Categorías ─────────────────────────────────────────────────────────

if page == "Categorías":
    st.title("Categorías")

    try:
        categories = get_categories_flat()
    except Exception as e:
        st.error(f"No se pudo conectar con la API: {e}")
        st.stop()

    # --- Formulario de creación ---
    with st.expander("➕ Nueva categoría"):
        with st.form("form_new_cat", clear_on_submit=True):
            name = st.text_input("Nombre *")
            description = st.text_input("Descripción")
            parent_map = {"(Sin categoría padre)": None}
            parent_map.update({cat_label(c): c["id"] for c in categories})
            parent_label = st.selectbox("Categoría padre", list(parent_map.keys()))
            if st.form_submit_button("Crear categoría"):
                if not name.strip():
                    st.error("El nombre es obligatorio.")
                else:
                    try:
                        api_post("/categories/", {
                            "name": name.strip(),
                            "description": description.strip(),
                            "parentId": parent_map[parent_label],
                        })
                        st.success("Categoría creada correctamente.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al crear la categoría: {e}")

    # --- Listado ---
    if not categories:
        st.info("No hay categorías todavía.")
    else:
        cat_names = {c["id"]: c["name"] for c in categories}
        for cat in categories:
            edit_key = f"editing_cat_{cat['id']}"
            with st.container(border=True):
                col_info, col_actions = st.columns([5, 1])
                indent = "\u00a0\u00a0" * cat.get("_depth", 0)
                parent_text = (
                    f"Padre: **{cat_names.get(cat['parentId'], cat['parentId'])}**"
                    if cat.get("parentId")
                    else "Sin categoría padre"
                )
                col_info.markdown(
                    f"{indent}**{cat['name']}** &nbsp;&nbsp; `id={cat['id']}`  \n"
                    f"{indent}{cat.get('description', '')}  \n"
                    f"{indent}{parent_text}"
                )
                with col_actions:
                    if st.button("✏️", key=f"btn_edit_cat_{cat['id']}", help="Editar"):
                        st.session_state[edit_key] = not st.session_state.get(edit_key, False)
                    if st.button("🗑️", key=f"btn_del_cat_{cat['id']}", help="Eliminar"):
                        try:
                            api_delete(f"/categories/{cat['id']}")
                            st.success(f"Categoría '{cat['name']}' eliminada.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al eliminar: {e}")

                if st.session_state.get(edit_key):
                    with st.form(f"form_edit_cat_{cat['id']}"):
                        new_name = st.text_input("Nombre *", value=cat["name"])
                        new_desc = st.text_input("Descripción", value=cat.get("description", ""))
                        parent_map_edit = {"(Sin categoría padre)": None}
                        parent_map_edit.update({
                            cat_label(c): c["id"]
                            for c in categories if c["id"] != cat["id"]
                        })
                        current_parent_key = next(
                            (k for k, v in parent_map_edit.items() if v == cat.get("parentId")),
                            "(Sin categoría padre)",
                        )
                        parent_keys = list(parent_map_edit.keys())
                        new_parent_label = st.selectbox(
                            "Categoría padre",
                            parent_keys,
                            index=parent_keys.index(current_parent_key),
                        )
                        col_save, col_cancel = st.columns(2)
                        if col_save.form_submit_button("💾 Guardar"):
                            if not new_name.strip():
                                st.error("El nombre es obligatorio.")
                            else:
                                try:
                                    api_put(f"/categories/{cat['id']}", {
                                        "name": new_name.strip(),
                                        "description": new_desc.strip(),
                                        "parentId": parent_map_edit[new_parent_label],
                                    })
                                    st.session_state[edit_key] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error al guardar: {e}")
                        if col_cancel.form_submit_button("✖ Cancelar"):
                            st.session_state[edit_key] = False
                            st.rerun()

# ── Página: Productos ──────────────────────────────────────────────────────────

elif page == "Productos":
    st.title("Productos")

    try:
        categories = get_categories_flat()
    except Exception as e:
        st.error(f"No se pudo conectar con la API: {e}")
        st.stop()

    cat_map = {c["id"]: c["name"] for c in categories}

    # --- Filtros ---
    col_search, col_filter = st.columns(2)
    search_name = col_search.text_input("🔍 Buscar por nombre")
    cat_filter_opts = {"Todas las categorías": None}
    cat_filter_opts.update({cat_label(c): c["id"] for c in categories})
    cat_filter_label = col_filter.selectbox("Filtrar por categoría", list(cat_filter_opts.keys()))
    selected_cat_id = cat_filter_opts[cat_filter_label]

    # Reset page when filters change
    if "prod_page" not in st.session_state:
        st.session_state.prod_page = 1
    filter_key = (search_name, selected_cat_id)
    if st.session_state.get("_prod_filter") != filter_key:
        st.session_state.prod_page = 1
        st.session_state["_prod_filter"] = filter_key

    # --- Formulario de creación ---
    with st.expander("➕ Nuevo producto"):
        with st.form("form_new_prod", clear_on_submit=True):
            p_name = st.text_input("Nombre *")
            p_desc = st.text_input("Descripción")
            p_price = st.number_input("Precio *", min_value=0.0, format="%.2f")
            cat_options = {cat_label(c): c["id"] for c in categories}
            if cat_options:
                p_cat_label = st.selectbox("Categoría *", list(cat_options.keys()))
                p_cat_id = cat_options[p_cat_label]
            else:
                st.warning("Debes crear al menos una categoría antes de añadir productos.")
                p_cat_id = None
            if st.form_submit_button("Crear producto"):
                if not p_name.strip():
                    st.error("El nombre es obligatorio.")
                elif p_cat_id is None:
                    st.error("Selecciona una categoría.")
                else:
                    try:
                        api_post("/products/", {
                            "name": p_name.strip(),
                            "description": p_desc.strip(),
                            "price": p_price,
                            "categoryId": p_cat_id,
                        })
                        st.success("Producto creado correctamente.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al crear el producto: {e}")

    # --- Listado con paginación ---
    try:
        products = get_products(
            name=search_name.strip() if search_name.strip() else None,
            category_id=selected_cat_id,
            page=st.session_state.prod_page,
            page_size=PAGE_SIZE,
        )
    except Exception as e:
        st.error(f"Error al obtener productos: {e}")
        st.stop()

    if not products and st.session_state.prod_page == 1:
        st.info("No hay productos que coincidan con los filtros.")
    else:
        st.caption(f"Página {st.session_state.prod_page} · {len(products)} producto(s)")
        for prod in products:
            edit_key = f"editing_prod_{prod['id']}"
            with st.container(border=True):
                col_info, col_actions = st.columns([5, 1])
                col_info.markdown(
                    f"**{prod['name']}** &nbsp;&nbsp; `id={prod['id']}`  \n"
                    f"{prod.get('description', '')}  \n"
                    f"Precio: **${prod['price']:.2f}** &nbsp;&nbsp; "
                    f"Categoría: **{cat_map.get(prod['categoryId'], prod['categoryId'])}**"
                )
                with col_actions:
                    if st.button("✏️", key=f"btn_edit_prod_{prod['id']}", help="Editar"):
                        st.session_state[edit_key] = not st.session_state.get(edit_key, False)
                    if st.button("🗑️", key=f"btn_del_prod_{prod['id']}", help="Eliminar"):
                        try:
                            api_delete(f"/products/{prod['id']}")
                            st.success(f"Producto '{prod['name']}' eliminado.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al eliminar: {e}")

                if st.session_state.get(edit_key):
                    with st.form(f"form_edit_prod_{prod['id']}"):
                        new_p_name = st.text_input("Nombre *", value=prod["name"])
                        new_p_desc = st.text_input("Descripción", value=prod.get("description", ""))
                        new_p_price = st.number_input(
                            "Precio *", value=float(prod["price"]), min_value=0.0, format="%.2f"
                        )
                        cat_opts_edit = {cat_label(c): c["id"] for c in categories}
                        cat_keys_edit = list(cat_opts_edit.keys())
                        cur_cat_label = next(
                            (k for k, v in cat_opts_edit.items() if v == prod["categoryId"]),
                            cat_keys_edit[0] if cat_keys_edit else "",
                        )
                        if cat_keys_edit:
                            new_cat_label = st.selectbox(
                                "Categoría *", cat_keys_edit,
                                index=cat_keys_edit.index(cur_cat_label),
                            )
                            new_cat_id = cat_opts_edit[new_cat_label]
                        else:
                            new_cat_id = prod["categoryId"]
                        col_save, col_cancel = st.columns(2)
                        if col_save.form_submit_button("💾 Guardar"):
                            if not new_p_name.strip():
                                st.error("El nombre es obligatorio.")
                            else:
                                try:
                                    api_put(f"/products/{prod['id']}", {
                                        "name": new_p_name.strip(),
                                        "description": new_p_desc.strip(),
                                        "price": new_p_price,
                                        "categoryId": new_cat_id,
                                    })
                                    st.session_state[edit_key] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error al guardar: {e}")
                        if col_cancel.form_submit_button("✖ Cancelar"):
                            st.session_state[edit_key] = False
                            st.rerun()

        # Paginación
        col_prev, col_info, col_next = st.columns([1, 2, 1])
        if col_prev.button("◀ Anterior", disabled=st.session_state.prod_page <= 1, key="prod_prev"):
            st.session_state.prod_page -= 1
            st.rerun()
        col_info.markdown(
            f"<div style='text-align:center'>Página {st.session_state.prod_page}</div>",
            unsafe_allow_html=True,
        )
        if col_next.button("Siguiente ▶", disabled=len(products) < PAGE_SIZE, key="prod_next"):
            st.session_state.prod_page += 1
            st.rerun()

# ── Página: Usuarios ──────────────────────────────────────────────────────────

elif page == "Usuarios":
    st.title("Usuarios")

    # --- Formulario de creación ---
    with st.expander("➕ Nuevo usuario"):
        with st.form("form_new_user", clear_on_submit=True):
            u_username = st.text_input("Nombre de usuario *")
            u_email = st.text_input("Email *")
            if st.form_submit_button("Crear usuario"):
                if not u_username.strip():
                    st.error("El nombre de usuario es obligatorio.")
                elif not u_email.strip():
                    st.error("El email es obligatorio.")
                else:
                    try:
                        api_post("/users/", {
                            "username": u_username.strip(),
                            "email": u_email.strip(),
                        })
                        st.success("Usuario creado correctamente.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al crear el usuario: {e}")

    # --- Listado ---
    try:
        users = get_users()
    except Exception as e:
        st.error(f"No se pudo conectar con la API: {e}")
        st.stop()

    if not users:
        st.info("No hay usuarios todavía.")
    else:
        st.caption(f"{len(users)} usuario(s)")
        for user in users:
            edit_key = f"editing_user_{user['id']}"
            with st.container(border=True):
                col_info, col_actions = st.columns([5, 1])
                col_info.markdown(
                    f"**{user['username']}** &nbsp;&nbsp; `id={user['id']}`  \n"
                    f"{user['email']}"
                )
                with col_actions:
                    if st.button("✏️", key=f"btn_edit_user_{user['id']}", help="Editar"):
                        st.session_state[edit_key] = not st.session_state.get(edit_key, False)
                    if st.button("🗑️", key=f"btn_del_user_{user['id']}", help="Eliminar"):
                        try:
                            api_delete(f"/users/{user['id']}")
                            st.success(f"Usuario '{user['username']}' eliminado.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al eliminar: {e}")

                if st.session_state.get(edit_key):
                    with st.form(f"form_edit_user_{user['id']}"):
                        new_username = st.text_input("Nombre de usuario *", value=user["username"])
                        new_email = st.text_input("Email *", value=user["email"])
                        col_save, col_cancel = st.columns(2)
                        if col_save.form_submit_button("💾 Guardar"):
                            if not new_username.strip():
                                st.error("El nombre de usuario es obligatorio.")
                            elif not new_email.strip():
                                st.error("El email es obligatorio.")
                            else:
                                try:
                                    api_put(f"/users/{user['id']}", {
                                        "username": new_username.strip(),
                                        "email": new_email.strip(),
                                    })
                                    st.session_state[edit_key] = False
                                    st.rerun()
                                except Exception as e:
                                    st.error(f"Error al guardar: {e}")
                        if col_cancel.form_submit_button("✖ Cancelar"):
                            st.session_state[edit_key] = False
                            st.rerun()

# ── Página: Reseñas ────────────────────────────────────────────────────────────

elif page == "Reseñas":
    st.title("Reseñas")

    try:
        all_products = get_products(page=1, page_size=100)
        all_users = get_users()
    except Exception as e:
        st.error(f"No se pudo conectar con la API: {e}")
        st.stop()

    prod_map = {p["id"]: p["name"] for p in all_products}
    user_map = {u["id"]: u["username"] for u in all_users}

    # --- Filtros ---
    col_prod_filter, col_user_filter = st.columns(2)
    prod_filter_opts = {"Todos los productos": None}
    prod_filter_opts.update({f"{p['name']} (id={p['id']})": p["id"] for p in all_products})
    prod_filter_label = col_prod_filter.selectbox("Filtrar por producto", list(prod_filter_opts.keys()))
    selected_prod_id = prod_filter_opts[prod_filter_label]

    user_filter_opts = {"Todos los usuarios": None}
    user_filter_opts.update({f"{u['username']} (id={u['id']})": u["id"] for u in all_users})
    user_filter_label = col_user_filter.selectbox("Filtrar por usuario", list(user_filter_opts.keys()))
    selected_user_id = user_filter_opts[user_filter_label]

    if "rev_page" not in st.session_state:
        st.session_state.rev_page = 1
    rev_filter_key = (selected_prod_id, selected_user_id)
    if st.session_state.get("_rev_filter") != rev_filter_key:
        st.session_state.rev_page = 1
        st.session_state["_rev_filter"] = rev_filter_key

    # --- Formulario de creación ---
    with st.expander("➕ Nueva reseña"):
        with st.form("form_new_review", clear_on_submit=True):
            rev_prod_opts = {f"{p['name']} (id={p['id']})": p["id"] for p in all_products}
            rev_user_opts = {f"{u['username']} (id={u['id']})": u["id"] for u in all_users}
            if not rev_prod_opts:
                st.warning("Debes crear al menos un producto antes de añadir reseñas.")
                rev_prod_id = None
            else:
                rev_prod_label = st.selectbox("Producto *", list(rev_prod_opts.keys()))
                rev_prod_id = rev_prod_opts[rev_prod_label]
            if not rev_user_opts:
                st.warning("Debes crear al menos un usuario antes de añadir reseñas.")
                rev_user_id = None
            else:
                rev_user_label = st.selectbox("Usuario *", list(rev_user_opts.keys()))
                rev_user_id = rev_user_opts[rev_user_label]
            rev_rating = st.slider("Puntuación *", min_value=1.0, max_value=5.0, step=0.5, value=3.0)
            rev_comment = st.text_area("Comentario")
            if st.form_submit_button("Crear reseña"):
                if rev_prod_id is None:
                    st.error("Selecciona un producto.")
                elif rev_user_id is None:
                    st.error("Selecciona un usuario.")
                else:
                    try:
                        api_post("/reviews/", {
                            "productId": rev_prod_id,
                            "userId": rev_user_id,
                            "rating": rev_rating,
                            "comment": rev_comment.strip() or None,
                        })
                        st.success("Reseña creada correctamente.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Error al crear la reseña: {e}")

    # --- Listado con paginación ---
    try:
        reviews = get_reviews(
            product_id=selected_prod_id,
            user_id=selected_user_id,
            page=st.session_state.rev_page,
            page_size=PAGE_SIZE,
        )
    except Exception as e:
        st.error(f"Error al obtener reseñas: {e}")
        st.stop()

    if not reviews and st.session_state.rev_page == 1:
        st.info("No hay reseñas que coincidan con los filtros.")
    else:
        st.caption(f"Página {st.session_state.rev_page} · {len(reviews)} reseña(s)")
        for rev in reviews:
            edit_key = f"editing_rev_{rev['id']}"
            prod_name = prod_map.get(rev["productId"], f"id={rev['productId']}")
            user_name = user_map.get(rev["userId"], f"id={rev['userId']}")
            stars = "⭐" * int(rev["rating"])
            with st.container(border=True):
                col_info, col_actions = st.columns([5, 1])
                col_info.markdown(
                    f"{stars} **{rev['rating']}** &nbsp;&nbsp; `id={rev['id']}`  \n"
                    f"Producto: **{prod_name}** &nbsp;&nbsp; Usuario: **{user_name}**  \n"
                    f"{rev.get('comment') or ''}"
                )
                with col_actions:
                    if st.button("✏️", key=f"btn_edit_rev_{rev['id']}", help="Editar"):
                        st.session_state[edit_key] = not st.session_state.get(edit_key, False)
                    if st.button("🗑️", key=f"btn_del_rev_{rev['id']}", help="Eliminar"):
                        try:
                            api_delete(f"/reviews/{rev['id']}")
                            st.success("Reseña eliminada.")
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error al eliminar: {e}")

                if st.session_state.get(edit_key):
                    with st.form(f"form_edit_rev_{rev['id']}"):
                        rev_prod_opts_e = {f"{p['name']} (id={p['id']})": p["id"] for p in all_products}
                        rev_user_opts_e = {f"{u['username']} (id={u['id']})": u["id"] for u in all_users}
                        prod_keys_e = list(rev_prod_opts_e.keys())
                        user_keys_e = list(rev_user_opts_e.keys())
                        cur_prod_label = next(
                            (k for k, v in rev_prod_opts_e.items() if v == rev["productId"]),
                            prod_keys_e[0] if prod_keys_e else "",
                        )
                        cur_user_label = next(
                            (k for k, v in rev_user_opts_e.items() if v == rev["userId"]),
                            user_keys_e[0] if user_keys_e else "",
                        )
                        new_prod_label = st.selectbox(
                            "Producto *", prod_keys_e, index=prod_keys_e.index(cur_prod_label)
                        )
                        new_user_label = st.selectbox(
                            "Usuario *", user_keys_e, index=user_keys_e.index(cur_user_label)
                        )
                        new_rating = st.slider(
                            "Puntuación *", min_value=1.0, max_value=5.0,
                            step=0.5, value=float(rev["rating"])
                        )
                        new_comment = st.text_area("Comentario", value=rev.get("comment") or "")
                        col_save, col_cancel = st.columns(2)
                        if col_save.form_submit_button("💾 Guardar"):
                            try:
                                api_put(f"/reviews/{rev['id']}", {
                                    "productId": rev_prod_opts_e[new_prod_label],
                                    "userId": rev_user_opts_e[new_user_label],
                                    "rating": new_rating,
                                    "comment": new_comment.strip() or None,
                                })
                                st.session_state[edit_key] = False
                                st.rerun()
                            except Exception as e:
                                st.error(f"Error al guardar: {e}")
                        if col_cancel.form_submit_button("✖ Cancelar"):
                            st.session_state[edit_key] = False
                            st.rerun()

        # Paginación
        col_prev, col_info, col_next = st.columns([1, 2, 1])
        if col_prev.button("◀ Anterior", disabled=st.session_state.rev_page <= 1, key="rev_prev"):
            st.session_state.rev_page -= 1
            st.rerun()
        col_info.markdown(
            f"<div style='text-align:center'>Página {st.session_state.rev_page}</div>",
            unsafe_allow_html=True,
        )
        if col_next.button("Siguiente ▶", disabled=len(reviews) < PAGE_SIZE, key="rev_next"):
            st.session_state.rev_page += 1
            st.rerun()

