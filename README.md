# pptzero

pptzero完整技能制作

完整版支持文稿转 PPT、学术报告、已有模板复用、可编辑 SVG 排版和讲稿。

技能作者 **ask** · [另一版本 pptzeroflash](https://github.com/ask-alter/pptzeroflash)

## 让智能体安装

复制下面一句发给支持安装本地技能的智能体。

> 请从 GitHub 仓库 https://github.com/ask-alter/pptzero 安装 pptzero 技能。使用 main 分支的仓库根目录，目录名为 pptzero，检查 SKILL.md 和运行依赖，安装后验证技能能否加载。

## 手动安装

[下载 ZIP](https://github.com/ask-alter/pptzero/archive/refs/heads/main.zip)，解压并将 pptzero-main 文件夹改名为 pptzero，放到智能体的 skills 目录。确保路径为 `skills/pptzero/SKILL.md`，再刷新技能列表或重启智能体。

使用 Python 3.10 或更高版本。在技能目录执行 `python -m pip install -r requirements.txt`。部分可选功能还需按流程配置外部工具。安装后运行 `python scripts/attribution_guard.py` 检查文件完整性。

## 使用示例

> 使用 pptzero，根据附件里的讲稿和 PowerPoint 模板制作 15 页可编辑的中文演示文稿，将讲稿放入备注，完成后检查排版。

## 来源与许可

本版本由 ask 整理发布，使用了 PPT Master 的代码和资源。原项目版权归 Hugo He 所有，详见 [MIT 许可证](LICENSE)。
