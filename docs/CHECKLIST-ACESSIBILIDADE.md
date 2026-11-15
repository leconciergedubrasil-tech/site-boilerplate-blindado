# Checklist de Acessibilidade — WCAG 2.2 AA

Critérios de aceitação mínimos para sites estáticos.

- [ ] Contraste mínimo 4.5:1 para texto normal, 3:1 para texto grande (1.4.3)
- [ ] Todos os elementos interativos acessíveis por teclado (2.1.1)
- [ ] Foco visível (2.4.7)
- [ ] Texto alternativo em imagens (1.1.1)
- [ ] `lang` correto no `<html>`

## Verificação opcional no CI
```yaml
- name: Acessibilidade (axe)
  run: npx --yes @axe-core/cli http://localhost:8080 --exit
```

## Referências
- WCAG 2.2 (ISO/IEC 40500)
