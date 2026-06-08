def test_dlt_assets_importable():
    """Vérifie que les assets dlt se chargent sans erreur."""
    from dagster_pipeline.assets.dlt_assets import dlt_ads, dlt_imports
    assert dlt_ads is not None
    assert dlt_imports is not None


def test_dlt_ads_asset_key():
    """Vérifie que l'asset dlt_ads a le bon nom."""
    from dagster_pipeline.assets.dlt_assets import dlt_ads
    assert list(dlt_ads.key.path) == ["dlt_ads"]


def test_dlt_imports_asset_key():
    """Vérifie que l'asset dlt_imports a le bon nom."""
    from dagster_pipeline.assets.dlt_assets import dlt_imports
    assert list(dlt_imports.key.path) == ["dlt_imports"]
