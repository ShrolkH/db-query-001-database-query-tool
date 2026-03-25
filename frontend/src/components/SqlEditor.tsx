import { useRef, useCallback } from 'react'
import Editor, { OnMount } from '@monaco-editor/react'
import type * as monaco from 'monaco-editor'

interface SqlEditorProps {
  value: string
  onChange: (value: string) => void
  onExecute?: () => void
  height?: string
  readOnly?: boolean
}

export function SqlEditor({
  value,
  onChange,
  onExecute,
  height = '300px',
  readOnly = false,
}: SqlEditorProps) {
  const editorRef = useRef<monaco.editor.IStandaloneCodeEditor | null>(null)

  const handleEditorMount: OnMount = useCallback((editor) => {
    editorRef.current = editor

    editor.addAction({
      id: 'execute-query',
      label: 'Execute Query',
      keybindings: [
        (window as unknown as { monaco: typeof monaco }).monaco?.KeyMod.CtrlCmd |
          (window as unknown as { monaco: typeof monaco }).monaco?.KeyCode.Enter,
      ],
      run: () => {
        onExecute?.()
      },
    })
  }, [onExecute])

  const handleChange = (newValue: string | undefined) => {
    onChange(newValue || '')
  }

  return (
    <div className="border border-gray-300 rounded overflow-hidden">
      <Editor
        height={height}
        language="sql"
        theme="vs-light"
        value={value}
        onChange={handleChange}
        onMount={handleEditorMount}
        options={{
          minimap: { enabled: false },
          fontSize: 14,
          lineNumbers: 'on',
          scrollBeyondLastLine: false,
          wordWrap: 'on',
          automaticLayout: true,
          readOnly,
          tabSize: 2,
          renderWhitespace: 'selection',
          folding: true,
          lineDecorationsWidth: 10,
          lineNumbersMinChars: 3,
        }}
      />
      {!readOnly && (
        <div className="bg-gray-100 px-3 py-1 text-xs text-gray-500 border-t">
          按 Ctrl+Enter 或 Cmd+Enter 执行查询
        </div>
      )}
    </div>
  )
}
