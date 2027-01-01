def test_public_and_admin_routers_import():
    from app.admin import router as admin_router
    from app.public import router as public_router

    assert admin_router.prefix == "/admin"
    assert public_router.prefix == "/blog"
    assert any(route.path.endswith("/media") for route in admin_router.routes)
    assert any(route.path.endswith("/popular") for route in public_router.routes)
