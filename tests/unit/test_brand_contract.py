from pathlib import Path


ROOT = Path(__file__).parents[2]


# 功能：验证 Python 包和项目配置目录已经切换为 OceanClaud 命名
# 设计：直接检查仓库结构，防止只修改界面文字却遗漏实际运行路径
def test_ocean_package_and_project_config_paths() -> None:
    assert (ROOT / "src" / "ocean_claud").is_dir()
    assert not (ROOT / "src" / "kama_claude").exists()
    assert (ROOT / ".ocean").is_dir()
    assert not (ROOT / ".kama").exists()


# 功能：验证安装入口全部使用 Ocean 命令
# 设计：读取 pyproject 原文，覆盖项目名、三个脚本和 wheel 包路径
def test_ocean_project_metadata_and_commands() -> None:
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'name = "OceanClaud"' in text
    assert 'ocean = "ocean_claud.cli.main:main"' in text
    assert 'ocean-core = "ocean_claud.core.app:run"' in text
    assert 'ocean-tui = "ocean_claud.tui.__main__:main"' in text
    assert 'packages = ["src/ocean_claud"]' in text


# 功能：验证 TUI 展示 OceanClaud 标题和用户指定的大 Logo
# 设计：检查稳定的标题与三行 Logo 片段，避免依赖终端渲染环境
def test_ocean_tui_brand_and_banner() -> None:
    text = (ROOT / "src" / "ocean_claud" / "tui" / "app.py").read_text(encoding="utf-8")
    assert 'TITLE = "OceanClaud"' in text
    assert "▄████▄  ▄▄▄▄ ▄▄▄▄▄" in text
    assert "▀████▀ ▀████ ██▄▄▄" in text
