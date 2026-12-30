// Insert before the original Back button action, after the guarded CDP connection.
  const { execFileSync } = await import('node:child_process');
  const probe = phase => {
    execFileSync('pwsh', ['-NoProfile', '-NonInteractive', '-File',
      join(process.env.GITHUB_WORKSPACE, 'hotkey.ps1'), phase], {stdio: 'inherit', timeout: 9000});
  };
  const enabled = settings.getByRole('checkbox', {name:'Enable quick launcher', exact:true});
  const shortcut = settings.locator('#overlay-shortcut');
  const recorder = settings.locator('[data-overlay-record]');
  await expect(enabled).toBeChecked();
  await expect(shortcut).toHaveValue('CommandOrControl+Shift+Space');
  await expect(recorder).toHaveText('Record');
  await recorder.click();
  try {
    await expect(recorder).toHaveText('Cancel');
    await expect(settings.locator('.overlay-settings-status')).toHaveText('Press your shortcut. Escape cancels.');
    probe('recording');
    await expect(recorder).toHaveText('Cancel');
  } finally {
    if ((await recorder.textContent()) === 'Cancel') await recorder.click();
  }
  await expect(recorder).toHaveText('Record');
  await expect(settings.locator('.overlay-settings-status')).toBeHidden();
  await expect(shortcut).toHaveValue('CommandOrControl+Shift+Space');
  await expect(enabled).toBeChecked();
  probe('restored');
  console.log('NATIVE_RECORDER verified release and restoration without saving or typing');
