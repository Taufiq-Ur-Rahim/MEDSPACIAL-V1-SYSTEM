def get_action_urls(instance, user, include_create=False):
    model_meta = instance._meta
    app_label = model_meta.app_label
    model_name = model_meta.model_name

    allowed_actions = getattr(
        instance,
        "allowed_actions",
        ["update", "delete", "detail"],
    )

    use_modal = getattr(
        instance,
        "use_modal",
        {"create": True, "update": True},
    )

    route_base = f"{app_label}:{model_name}"
    action_urls = {}

    is_superuser = getattr(user, "is_superuser", False)
    is_platform_admin = (
        app_label == "users"
        and getattr(user, "is_platform_admin", False)
    )

    def has_action_permission(action):
        return (
            is_superuser
            or is_platform_admin
            or user.has_perm(f"{app_label}.{action}_{model_name}")
        )

    if "detail" in allowed_actions:
        action_urls["detail"] = f"{route_base}_detail"

    if "list" in allowed_actions:
        action_urls["list"] = f"{route_base}_list"

    if include_create and "create" in allowed_actions:
        if has_action_permission("add"):
            action_urls["create"] = f"{route_base}_create"
            action_urls["modal_create"] = f"{route_base}_create"
            action_urls["use_modal_create"] = use_modal.get("create", True)

    if "update" in allowed_actions and has_action_permission("change"):
        action_urls["update"] = f"{route_base}_update"
        action_urls["modal_update"] = f"{route_base}_update"
        action_urls["use_modal_update"] = use_modal.get("update", True)

    if "delete" in allowed_actions and has_action_permission("delete"):
        action_urls["delete"] = f"{route_base}_delete"

    if "modal_detail" in allowed_actions:
        action_urls["modal_detail"] = f"{route_base}_modal_detail"

    if "export_excel" in allowed_actions and has_action_permission("view"):
        action_urls["export_excel"] = True

    if "export_csv" in allowed_actions and has_action_permission("view"):
        action_urls["export_csv"] = True

    if "import_excel" in allowed_actions and has_action_permission("add"):
        action_urls["import_excel"] = True

    if "import_csv" in allowed_actions and has_action_permission("add"):
        action_urls["import_csv"] = True

    return action_urls