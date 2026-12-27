# 改编说明

本目录中的企业微信与微信外观层于 2026-12-27 基于 `Jack-Cherish/BiliShu` 仓库公开的 `4.13.9` 生成脚本制作。

原项目及其依赖的版权、MIT 许可、第三方素材和商标说明继续适用，详见同目录 `LICENSE`、`NOTICE` 以及各用户脚本头部保留的声明。本改编未移除原脚本中的来源链接与许可文本。

`overlay/` 保存了可复现的构建脚本和两份主题 CSS。对上游仓库运行：

```bash
python3 overlay/build_variants.py --upstream /path/to/BiliShu --out ./rebuilt
```

即可从同版本的 `biliding.user.js`、`redding.user.js`、`douding.user.js` 重建六款脚本。
