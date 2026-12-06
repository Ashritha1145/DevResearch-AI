import ast


def answer_from_evidence(query, source_files, search_result):
    sources = {f['file_path']: f['content'] for f in source_files}
    evidence = []
    seen = set()
    for hit in search_result.get('results', []):
        path = hit['file_path']
        text = sources.get(path, '')
        try:
            tree = ast.parse(text)
            options = [n for n in ast.walk(tree)
                       if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                       and n.lineno <= hit['end_line']
                       and n.end_lineno >= hit['start_line']]
        except (SyntaxError, ValueError):
            options = []
        # Favor the definition with the largest overlap with the retrieved chunk.
        options.sort(key=lambda n: (-max(0, min(n.end_lineno, hit['end_line']) - max(n.lineno, hit['start_line']) + 1), n.end_lineno-n.lineno))
        if options:
            node = options[0]
            start, end = node.lineno, node.end_lineno
            key = (path, start, end)
            if key in seen:
                continue
            calls = sorted({ast.unparse(n.func) for n in ast.walk(node) if isinstance(n, ast.Call)})[:10]
            excerpt_end = min(end, start + 49)
            item = {'file_path': path, 'start_line': start, 'end_line': end,
                    'excerpt_end_line': excerpt_end, 'name': node.name,
                    'documentation': ast.get_docstring(node) or '',
                    'call_expressions': calls, 'score': hit['score'],
                    'content': '\n'.join(text.splitlines()[start-1:excerpt_end])}
        else:
            key = (path, hit['start_line'], hit['end_line'])
            if key in seen:
                continue
            item = {**hit, 'name': '', 'documentation': '', 'call_expressions': [], 'excerpt_end_line': hit['end_line']}
        seen.add(key)
        evidence.append(item)
        if len(evidence) == 4:
            break
    parts = []
    for item in evidence:
        label = item['name'] or 'Code excerpt'
        doc = item['documentation']
        description = (doc.split('\n\n')[0][:600] if doc else 'No function documentation was extracted; inspect the source excerpt.')
        calls = ', '.join(item['call_expressions'])
        parts.append(f"{label} — {description}" + (f"\nCall expressions: {calls}." if calls else '') + f"\nSource: {item['file_path']}:{item['start_line']}-{item['end_line']}")
    return {'query': query, 'mode': 'extractive_evidence',
            'answer': '\n\n'.join(parts) if parts else 'No source evidence was retrieved.',
            'evidence': evidence, 'total_chunks': search_result.get('total_chunks', 0),
            'limitations': 'Extractive summary of retrieved code, not a generative answer. Relevance and runtime behavior are not guaranteed.'}


def verification_report(data):
    files = data.get('files', [])
    python_files = [f for f in files if f.get('language') == 'python']
    syntax_errors = [f['file_path'] for f in python_files if f.get('syntax_errors') is True]
    syntax_checked = sum(f.get('syntax_errors') is False or f.get('syntax_errors') is True for f in python_files)
    graph = data.get('knowledge_graph', {})
    nodes, edges = graph.get('nodes', []), graph.get('edges', [])
    ids = {n['id'] for n in nodes}
    dangling = [e for e in edges if e['source'] not in ids or e['target'] not in ids]
    graph_present = 'nodes' in graph and 'edges' in graph
    graph_ok = graph_present and not dangling and len(ids) == len(nodes) and graph.get('total_nodes') == len(nodes) and graph.get('total_edges') == len(edges)
    r = data.get('call_resolution', {})
    counts = [r.get(k) for k in ('total_calls','total_resolved','total_unresolved','total_ambiguous')]
    counts_ok = all(isinstance(n,int) for n in counts) and counts[0] == sum(counts[1:])
    skipped = data.get('total_skipped', 0)
    checks = [
        {'name':'Python syntax (parsed files)', 'status':'fail' if syntax_errors else ('pass' if syntax_checked and syntax_checked == len(python_files) else 'review'), 'details': f'{syntax_checked} Python files checked; {len(syntax_errors)} flagged.'},
        {'name':'Knowledge graph consistency', 'status':'pass' if graph_ok else ('fail' if graph_present else 'review'), 'details':f'{len(nodes)} nodes, {len(edges)} edges, {len(dangling)} dangling edges.'},
        {'name':'Call count consistency', 'status':'pass' if counts_ok else 'review', 'details':'Resolved, unresolved and ambiguous counts should sum to total calls.'},
        {'name':'Source retrieval', 'status':'review' if skipped or not files else 'pass', 'details':f'{len(files)} files returned; {skipped} skipped. The requested file cap still applies.'}
    ]
    return {'repository':data.get('repository'), 'checks':checks, 'syntax_error_files':syntax_errors,
            'total_parsed':data.get('total_parsed'), 'total_skipped':skipped,
            'call_resolution':dict(zip(('total_calls','total_resolved','total_unresolved','total_ambiguous'), counts)),
            'limitations':'Static checks of the analyzed subset only. No tests executed; unresolved calls are not automatically bugs. This is not a security audit or proof of correctness.'}
