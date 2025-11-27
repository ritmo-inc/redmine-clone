.PHONY: zip-export zip-list zip-clean

# プレゼント配布用ZIP作成
zip-export:
	mkdir -p dist
	zip -r dist/redmine-clone.zip . \
		-x@.gitignore \
		-x ".git/*" \
		-x ".github/*" \
		-x ".claude/*" \
		-x "CLAUDE.md" \
		-x ".devcontainer/*" \
		-x ".tool-versions" \
		-x "material/*" \
		-x "prompt/*" \
		-x "render.yaml" \
		-x "dist/*" \
		-x "Makefile" \
		-x "Taskfile.yml" \
		-x "renovate.json"
	@echo ""
	@echo "============================================"
	@echo "dist/redmine-clone.zip を作成しました"
	@echo "============================================"

# ZIP内容の確認
zip-list:
	@if [ -f dist/redmine-clone.zip ]; then \
		unzip -l dist/redmine-clone.zip; \
	else \
		echo "dist/redmine-clone.zip が見つかりません"; \
		echo "make zip-export を実行してください"; \
	fi

# ZIP削除
zip-clean:
	rm -f dist/redmine-clone.zip
	@echo "dist/redmine-clone.zip を削除しました"
