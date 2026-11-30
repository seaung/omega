async def test_vulnerability_closure_flow(client):
    created = await client.post(
        '/api/v1/vulnerabilities',
        json={
            'vuln_no': 'VULN-E2E-0001',
            'title': 'Web 应用存在 SQL 注入风险',
            'severity': 'critical',
            'source': 'test',
        },
    )
    assert created.status_code == 200
    vulnerability_id = created.json()['data']['id']

    expected_nodes = ['assign', 'confirm', 'fix', 'retest', 'close', 'archive']
    for next_node in expected_nodes:
        response = await client.post(
            f'/api/v1/vulnerabilities/{vulnerability_id}/transition',
            json={'action': next_node, 'comment': f'流转至 {next_node}'},
        )
        assert response.status_code == 200, response.text
        assert response.json()['data']['next_node'] == next_node

    final = await client.get(f'/api/v1/vulnerabilities/{vulnerability_id}')
    assert final.json()['data']['status'] == 'archived'

    history = await client.get(f'/api/v1/vulnerabilities/{vulnerability_id}/history')
    assert len(history.json()['data']) >= 6
