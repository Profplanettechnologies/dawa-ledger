import { describe, expect, test } from 'vitest';
import { safeHref } from './links';

describe('safeHref', () => {
  test('keeps a web address', () => {
    expect(safeHref(' https://www.kemsa.co.ke '))
      .toBe('https://www.kemsa.co.ke/');
  });

  test.each([
    null, 'www.nganga.example', 'https//tiva.example',
    'mailto:orders@tiva.example',
  ])('refuses %s', (text) => {
    expect(safeHref(text)).toBeUndefined();
  });
});
