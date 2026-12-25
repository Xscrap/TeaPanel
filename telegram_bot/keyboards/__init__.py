"""
TeaPanel Bot، Keyboards package
منوهای Inline بر اساس بخش‌های ربات؛ همهٔ کیبوردها از main_menu ناوبری مشترک دارند.
"""
from .main_menu import (
    main_menu, reply_keyboard, contact_request_keyboard,
    connect_guide, guide_text, welcome_text,
    deposit_amounts, admin_deposit_actions, confirm_reject,
    purchase_confirm, back_home, back_home_row, cancel_row, home_row,
)
from .account import account_menu, link_menu, subscription_menu
from .wallet import wallet_menu
from .services import services_menu, server_detail_row
from .support import (support_menu, ticket_categories, ticket_view,
                      ticket_item_row)
from .notifications import notifications_menu, security_menu, unbind_confirm_kb
from .admin import (admin_menu, ticket_actions, receipts_menu_back,
                    admin_row_actions, confirm_remove_admin,
                    capacity_keyboard, service_row_actions,
                    svc_use_plan_keyboard, svc_confirm_keyboard,
                    svc_back_to_service)

__all__ = [
    "main_menu", "reply_keyboard", "contact_request_keyboard",
    "connect_guide", "guide_text", "welcome_text",
    "deposit_amounts", "admin_deposit_actions", "confirm_reject",
    "purchase_confirm", "back_home", "back_home_row", "cancel_row", "home_row",
    "account_menu", "link_menu", "subscription_menu",
    "wallet_menu", "services_menu", "server_detail_row",
    "support_menu", "ticket_categories", "ticket_view", "ticket_item_row",
    "notifications_menu", "security_menu", "unbind_confirm_kb",
    "admin_menu", "ticket_actions", "receipts_menu_back",
    "admin_row_actions", "confirm_remove_admin",
    "capacity_keyboard", "service_row_actions",
    "svc_use_plan_keyboard", "svc_confirm_keyboard", "svc_back_to_service",
]
