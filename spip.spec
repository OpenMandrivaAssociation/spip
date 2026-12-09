Name:		spip
Version:	4.4.33
Release:	1
Summary:	CMS tool for Internet
License:	GPLv2+
Group:		System/Servers
URL:		https://www.spip.net/
Source0:	https://files.spip.net/spip/archives/spip-v%{version}.zip
BuildArch:	noarch

%description
SPIP is a publishing system for collaborative websites.
4.4.33 refreshes the private area, plugins-dist, and blocks PHP execution
under IMG and local directories.

To finish the installation, open http://localhost/spip/ecrire/

%prep
%setup -q -c
rm -f .gitattributes .gitignore phpcs.xml.dist remove.txt
find . -type f -exec chmod 644 {} +

%build
:

%install
install -d -m 755 %{buildroot}%{_var}/www/%{name}
cp -a * %{buildroot}%{_var}/www/%{name}/
# 4.4 blocks PHP under IMG and local only once this file is named .htaccess.
cp -a htaccess.txt %{buildroot}%{_var}/www/%{name}/.htaccess

install -d -m 755 %{buildroot}%{_sysconfdir}/logrotate.d
cat > %{buildroot}%{_sysconfdir}/logrotate.d/%{name} <<EOF
/var/log/httpd/spip.log {
    weekly
    rotate 4
    missingok
    notifempty
    compress
    sharedscripts
    postrotate
        /bin/systemctl reload httpd.service > /dev/null 2>&1 || true
    endscript
}
EOF

install -d -m 755 %{buildroot}%{_webappconfdir}
cat > %{buildroot}%{_webappconfdir}/%{name}.conf <<EOF
Alias /spip %{_var}/www/spip

<Directory %{_var}/www/spip>
    AllowOverride All
    DirectoryIndex index.php
    Require all granted
</Directory>
EOF

# A glob of the web root pulls these trees in, and listing them again for
# the apache ownership then reports every child twice. Write one manifest.
# clean_files removes VCS leftovers after %%install, so drop them first.
WEB=%{buildroot}%{_var}/www/%{name}
find "$WEB" \( -type f -o -type l \) \( \
	-name '#*#' -o -name '*.orig' -o -name '*~' -o -name DEADJOE \
	-o -name .cvsignore -o -name .gitignore -o -name '*.rej' \
	-o -name '*.bak' -o -name '*.SUMS' -o -name TAGS \
	-o -name .deps -o -name .P -o -name core \) -delete
# %%dir keeps a directory from pulling its children in a second time.
find "$WEB" -mindepth 1 \
	\( -path "$WEB/IMG" -o -path "$WEB/IMG/*" \
	   -o -path "$WEB/tmp" -o -path "$WEB/tmp/*" \
	   -o -path "$WEB/local" -o -path "$WEB/local/*" \
	   -o -path "$WEB/config" -o -path "$WEB/config/*" \) -prune \
	-o -type d -print | sed "s|^%{buildroot}||" | sort | while read -r path; do
		echo "%%dir $path"
	done > %{_builddir}/%{name}.files
find "$WEB" -mindepth 1 \
	\( -path "$WEB/IMG" -o -path "$WEB/IMG/*" \
	   -o -path "$WEB/tmp" -o -path "$WEB/tmp/*" \
	   -o -path "$WEB/local" -o -path "$WEB/local/*" \
	   -o -path "$WEB/config" -o -path "$WEB/config/*" \) -prune \
	-o \( -type f -o -type l \) -print | sed "s|^%{buildroot}||" | sort \
	>> %{_builddir}/%{name}.files
for d in IMG tmp local config; do
	find "$WEB/$d" -type d | sed "s|^%{buildroot}||" | sort | while read -r path; do
		echo "%%dir %%attr(2775,root,apache) $path"
	done
	find "$WEB/$d" \( -type f -o -type l \) | sed "s|^%{buildroot}||" | sort | while read -r path; do
		echo "%%attr(644,root,apache) $path"
	done
done >> %{_builddir}/%{name}.files

%post
%create_ghostfile /var/log/httpd/spip.log apache apache 640

%files -f %{_builddir}/%{name}.files
%doc CHANGELOG.md LICENSE README.md SECURITY.md
%dir %{_var}/www/%{name}
%config(noreplace) %{_webappconfdir}/%{name}.conf
%config(noreplace) %{_sysconfdir}/logrotate.d/%{name}

%changelog
* Mon May 23 2011 Sandro Cazzaniga <kharec@mandriva.org> 2.1.1-1mdv2011.0
+ Revision: 677575
- clean spec
- new version 2.1.1
- fix %%prep
- update file list

* Wed Dec 08 2010 Oden Eriksson <oeriksson@mandriva.com> 2.0.10-3mdv2011.0
+ Revision: 614948
- the mass rebuild of 2010.1 packages

* Tue Jan 19 2010 Guillaume Rousse <guillomovitch@mandriva.org> 2.0.10-2mdv2010.1
+ Revision: 493886
- rely on filetrigger for reloading apache configuration begining with 2010.1, rpm-helper macros otherwise

* Sun Dec 13 2009 Olivier Thauvin <nanardon@mandriva.org> 2.0.10-1mdv2010.1
+ Revision: 478141
- 2.0.10

* Sun Aug 09 2009 Frederik Himpe <fhimpe@mandriva.org> 2.0.9-1mdv2010.0
+ Revision: 412965
- Update to new version 2.0.9

* Fri Jul 31 2009 Frederik Himpe <fhimpe@mandriva.org> 2.0.8-1mdv2010.0
+ Revision: 405232
- Update to new version 2.0.8

* Fri Jan 23 2009 Jérôme Soyer <saispo@mandriva.org> 2.0-1mdv2009.1
+ Revision: 332878
- New upstream release

* Sat Aug 02 2008 Thierry Vignaud <tv@mandriva.org> 1.9.2c-4mdv2009.0
+ Revision: 260950
- rebuild

* Tue Jul 29 2008 Thierry Vignaud <tv@mandriva.org> 1.9.2c-3mdv2009.0
+ Revision: 252951
- rebuild
- kill re-definition of %%buildroot on Pixel's request

  + Olivier Blin <oblin@mandriva.com>
    - restore BuildRoot

* Thu Dec 13 2007 Anne Nicolas <ennael@mandriva.org> 1.9.2c-1mdv2008.1
+ Revision: 119561
- New version, fix security issues

* Tue Aug 14 2007 Anne Nicolas <ennael@mandriva.org> 1.9.2-2mdv2008.0
+ Revision: 63505
- Fix description typo (#30944)


* Tue Feb 27 2007 Anne Nicolas <anne.nicolas@mandriva.com> 1.9.2-1mdv2007.0
+ Revision: 126187
- New version
- Correct pear
- Import spip

* Thu Oct 12 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.9.1-2mdk
- new revision

* Mon Sep 11 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.9.1-1mdk
- new version : new tags and filters, bug fixes

* Sun Jul 02 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.9.0-3mk
- fix postinstall and delete order

* Sun Jul 02 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.9.0-2mk
- add apache configuration

* Sun Jul 02 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.9.0-1mk
- new version
- use /var/www as web root

* Sat Mar 18 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.8.3-1mdk
- new version

* Wed Feb 15 2006 Anne Nicolas <anne.nicolas@mandriva.com> 1.8.2-2mdk
- new version : bugs fix

* Sat Oct 22 2005 Anne Nicolas <anne.nicolas@mandriva.com> 1.8.2-1mdk
- new version
- clean spec

* Mon Apr 18 2005 ANne Nicolas <anne.nicolas@mandriva.com> 1.8-1mdk
- new version

* Fri Feb 18 2005 Oden Eriksson <oeriksson@mandrakesoft.com> 1.7.2-2mdk
- spec file cleanups, remove the ADVX-build stuff

* Thu Jul 08 2004 Anne Nicolas <anne@mandrake.org> 1.7.2-1mdk
- new version

* Tue Apr 27 2004 Guillaume Rousse <guillomovitch@mandrake.org> 1.7.1-3mdk
- fix install (cpjc <cpjc@free.fr>)

* Wed Apr 21 2004 Guillaume Rousse <guillomovitch@mandrake.org> 1.7.1-2mdk
- fix order
- fix changelog
- user rpm-helper facility to create empty files

* Wed Apr 21 2004 Anne Nicolas <anne@lea-linux.org> 1.7.1-1mdk
- new release

