#!/bin/bash
# 已调整使用说明与状态提示。
set -e

echo "正在将 React 应用打包为单个 HTML 文件……"

# 必须从目标工程根目录执行
if [ ! -f "package.json" ]; then
  echo "错误：未找到 package.json，请从目标工程根目录运行。"
  exit 1
fi

if [ ! -f "index.html" ]; then
  echo "错误：目标工程根目录未找到 index.html。"
  echo "打包需要以 index.html 作为入口。"
  exit 1
fi

# 会联网安装依赖并更新目标工程的依赖文件
echo "正在安装打包依赖……"
pnpm add -D parcel @parcel/config-default parcel-resolver-tspaths html-inline

# 已有配置保留，缺失时创建支持路径别名的配置
if [ ! -f ".parcelrc" ]; then
  echo "正在创建支持路径别名的 Parcel 配置……"
  cat > .parcelrc << 'EOF'
{
  "extends": "@parcel/config-default",
  "resolvers": ["parcel-resolver-tspaths", "..."]
}
EOF
fi

# 清理固定名称的旧产物，执行前应确认归属及保留需求
echo "正在清理当前工程的 dist 和 bundle.html……"
rm -rf dist bundle.html

echo "正在使用 Parcel 构建……"
pnpm exec parcel build index.html --dist-dir dist --no-source-maps

echo "正在内联打包资源……"
pnpm exec html-inline dist/index.html > bundle.html

FILE_SIZE=$(du -h bundle.html | cut -f1)

echo ""
echo "打包流程已完成。"
echo "输出：bundle.html ($FILE_SIZE)"
echo ""
echo "可将此 HTML 文件作为产物交付；外部接口或资源依赖仍需核对。"
echo "需要本地预览时，按本次授权在浏览器打开 bundle.html。"