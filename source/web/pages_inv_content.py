"""Text content for the /investors/* pages (module pages_inv).
Every fact here is taken from the live listing (api/investors) and from the text of the PDF each page links to.
Block kinds: ('points', [(lead, text)]), ('list', [text]), ('table', heads, rows), ('steps', [(title, text)]), ('dd', dos, donts),
('defs', [(term, text)]), ('kv', [(label, value)]), ('cards', [(icon, title, text)]), ('p', [text]), ('contacts', rows)."""

# slug -> meta. nav = short label used in side nav and search; h1 = page title; sub = one-line description (hero)
META = {
 'announcements': dict(nav='Announcements', h1='Corporate announcements', group='Company filings', icon='bell',
    sub='Official announcements and regulatory disclosures for Indiabulls Securities Limited. Some older filings are in the name of Indiabulls Ventures Limited.',
    desc='Corporate announcements and regulatory disclosures, including older filings of Indiabulls Ventures Limited.'),
 'notices': dict(nav='Notices', h1='Notices', group='Company filings', icon='doc',
    sub='AGM notices and other shareholder notices, with the PDF for each year.', desc='AGM and shareholder notices published by the company.'),
 'annual-reports': dict(nav='Annual reports', h1='Annual reports', group='Company filings', icon='book',
    sub='Annual reports by financial year. Open any report as a PDF.', desc='Annual reports by financial year.'),
 'annual-return': dict(nav='Annual return', h1='Annual return', group='Company filings', icon='doc',
    sub='Annual returns, CSR policy and CSR committee documents.', desc='Annual return filings and CSR committee documents.'),
 'balance-sheet': dict(nav='Balance sheet', h1='Balance sheet', group='Company filings', icon='chart',
    sub='Balance sheets of group companies for FY18 and FY19.', desc='Balance sheets of group companies.'),
 'financials': dict(nav='Financials', h1='Financials', group='Company filings', icon='trend',
    sub='Quarterly results and earnings updates from 2007 onwards.', desc='Quarterly results and earnings updates.'),
 'buy-back': dict(nav='Buy back', h1='Buy back', group='Company filings', icon='swap',
    sub='The Indiabulls Ventures Limited buy-back: letter of offer and tender form.', desc='Letter of offer and tender form for the Indiabulls Ventures Limited buy-back.'),

 'investor-complaint-data-stock-broker': dict(nav='Complaint data: stock broker', h1='Investor complaint data: stock broker', group='Complaints and grievances', icon='headset',
    sub='Complaints received and resolved by Indiabulls Securities as a stock broker: this month, month by month and year by year.',
    desc='Investor complaint data for the stock broker business: monthly and annual disposal of complaints.'),
 'investor-complaint-data-depository-participant': dict(nav='Complaint data: depository participant', h1='Investor complaint data: depository participant', group='Complaints and grievances', icon='headset',
    sub='Complaints received and resolved by Indiabulls Securities as a depository participant: this month, month by month and year by year.',
    desc='Investor complaint data for the depository participant business: monthly and annual disposal of complaints.'),
 'procedure-for-filing-a-complaint-and-finding-out-status': dict(nav='Filing a complaint and checking status', h1='Filing a complaint and finding out its status', group='Complaints and grievances', icon='headset',
    sub='How to raise a complaint with Indiabulls Securities and how to check where it stands.', desc='How to file a complaint and check its status using your ticket number.'),
 'member-detail': dict(nav='Member details', h1='Member details', group='Complaints and grievances', icon='users',
    sub='Registration details, key managerial personnel, compliance officers and the list of authorised persons.',
    desc='Details of trading member and depository participant, key managerial personnel and compliance officers.'),

 'advisory-for-investors': dict(nav='Advisory for investors', h1='Advisory for investors', group='Investor protection', icon='shield',
    sub='Eight things every investor should know about funds, securities and fixed-return schemes.', desc='Exchange advisory: beware of guaranteed returns, keep funds and contact details up to date.'),
 'important-guidelines': dict(nav='Important guidelines', h1='Important guidelines', group='Investor protection', icon='book',
    sub='Policies, rights and obligations, forms and guidelines, in English and 15 other Indian languages.', desc='Policies, account forms and guidelines in English and Indian languages.'),
 'risk-disclosures': dict(nav='Risk disclosures', h1='Risk disclosures', group='Investor protection', icon='shield',
    sub='What the SEBI study found about individual traders in equity futures and options.', desc='Risk disclosure on equity derivatives from the SEBI study of 25 January 2023.'),
 'investor-awareness-regarding-revised-guidelines-on-margin-collection': dict(nav='Margin collection guidelines', h1='Revised guidelines on margin collection', group='Investor protection', icon='lock',
    sub='Five points on pledging securities as margin and paying upfront margin.', desc='Investor awareness on the revised margin collection guidelines effective 1 September 2020.'),
 'segregation-and-monitoring-of-collateral-at-client-level': dict(nav='Collateral segregation', h1='Segregation and monitoring of collateral at client level', group='Investor protection', icon='layers',
    sub='The SEBI framework and the exchange circulars that implement it.', desc='SEBI framework for segregation and monitoring of collateral at client level, with exchange circulars.'),
 'dos-and-donts-for-authorised-person-ap': dict(nav="Do's and don'ts for authorised persons", h1="Do's and don'ts for authorised persons", group='Investor protection', icon='users',
    sub="What an authorised person (AP) of Indiabulls Securities must and must not do.", desc="Do's and don'ts for authorised persons (AP)."),
 'valid-upi-handles-for-fundtransfer': dict(nav='Valid UPI handles', h1='Valid UPI handles for fund transfer', group='Investor protection', icon='wallet',
    sub='Only the valid UPI handle shown here is permitted for adding funds to your trading account.', desc='Valid UPI handle for fund transfers as per the SEBI circular of 11 June 2025.'),
 'details-of-client-bank-account': dict(nav='Client bank accounts', h1='Details of client bank account', group='Investor protection', icon='wallet',
    sub='The only bank accounts you should use to pay money into your trading account.', desc='Upstreaming client nodal bank accounts (USCNBA) of Indiabulls Securities.'),

 'investor-charter-stock-broker': dict(nav='Investor charter: stock broker', h1='Investor charter: stock broker', group='Charters and policies', icon='book',
    sub='Vision, services, your rights, timelines, dos and don\'ts and how to raise a grievance.', desc='Investor charter for stock brokers.'),
 'investor-charter-for-depository-depository-participants': dict(nav='Investor charter: depository', h1='Investor charter for depositories and depository participants', group='Charters and policies', icon='book',
    sub='Services, processing timelines and the grievance process for demat account holders.', desc='Investor charter for depositories and depository participants.'),
 'policies-and-codes': dict(nav='Policies and codes', h1='Policies and codes', group='Charters and policies', icon='doc',
    sub='The CSR policy and the whistle blower policy.', desc='CSR policy and whistle blower policy.'),
 'gtt-risk-management-policy-terms-of-use': dict(nav='GTT policy and terms', h1='GTT: risk management policy and terms of use', group='Charters and policies', icon='target',
    sub='How Good Till Triggered orders work, what they need and what can go wrong.', desc='Risk management policy and terms of use for GTT (Good Till Triggered) orders.'),
 'stock-sip-terms-of-use': dict(nav='Stock SIP terms of use', h1='Stock SIP: terms of use', group='Charters and policies', icon='repeat',
    sub='How Stock SIP orders are placed, when they run and what to keep in mind.', desc='Terms of use for Stock SIP orders.'),
 'refund-and-cancellation': dict(nav='Refund and cancellation', h1='Refund and cancellation policy', group='Charters and policies', icon='swap',
    sub='When a payment-gateway payment can be refunded and how to ask for it.', desc='Refund and cancellation policy for payments made through the payment gateway.'),

 'frequently-asked-questions-faqs': dict(nav='FAQs', h1='Frequently asked questions', group='Help', icon='headset',
    sub='Account opening, funds, trading, MTF, mutual funds and more, answered in one PDF.', desc='Frequently asked questions on accounts, funds, trading, MTF and mutual funds.'),
 'procedure-for-opening-an-account': dict(nav='Opening an account', h1='Procedure for opening an account', group='Help', icon='rocket',
    sub='Every step of the online account opening journey on the app and the web.', desc='Online account opening procedure step by step.'),
}

GROUPS = ['Company filings', 'Complaints and grievances', 'Investor protection', 'Charters and policies', 'Help']

CONTENT = {}

CONTENT['advisory-for-investors'] = dict(
  sections=[('Attention investors', 'points', [
    ('Beware of fixed or guaranteed returns.', 'Brokers, their authorised persons or associates are not authorised to offer fixed, guaranteed, regular returns or capital protection on your investment, or to sign a loan agreement to pay interest on funds you give them. If a member defaults, claims for funds or securities given under such an arrangement will not be accepted by the exchange committee.'),
    ('Do not keep funds idle with the broker.', 'If you have not done any transaction for 30 calendar days, your broker must return the credit balance within three working days. Claims for funds and securities with no transaction on the exchange are not accepted if a member defaults.'),
    ('Check how often your account is settled.', 'If you opted for a running account, the broker must settle it at least once in 90 days (30 days if you chose 30-day settlement). If a trading member is declared a defaulter, client claims follow the exchange norms for compensation from the Investor Protection Fund (IPF).'),
    ('Securities offered as margin stay in your account.', 'Brokers cannot accept a transfer of securities as margin. They can be pledged to the broker only by a margin pledge created in the depository system. Do not place securities with the broker, an associate or an authorised person for any reason. A broker may take your securities only to settle securities you have sold.'),
    ('Keep your mobile number and email ID updated.', 'Both are mandatory and must be recorded with your broker and in exchange records. If you are not getting messages from the exchange or depositories regularly, take it up with your broker or the exchange at once.'),
    ('Do not ignore exchange emails and SMS about your trades.', 'Check them against your contract notes and statement of account. Report any difference to your broker in writing straight away. If the broker does not respond, take it up with the exchange or depository.'),
    ('Check exchange messages every week.', 'Compare the funds and securities balances reported by the trading member with the weekly statement of account from your broker. Raise a concern with the exchange if you see a difference.'),
    ('Pay only a SEBI-registered stock broker.', 'Do not transfer funds for trading to anyone else, including an authorised person or an associate of the broker.'),
  ])],
  links=[('BSE: claims against a defaulter', 'https://www.bseindia.com/static/investors/Claim_against_Defaulter.aspx'), ('NSE: defaulter section', 'https://www.nseindia.com/invest/about-defaulter-section')],
  faq=[('Can a broker promise me fixed returns?', 'No. Brokers, their associates and authorised persons are not authorised to offer fixed, guaranteed or regular returns or capital protection.'),
       ('How soon must my broker return an idle credit balance?', 'Within three working days, if you have not done any transaction in the last 30 calendar days.'),
       ('Can I give my shares to my broker as margin?', 'No. Securities given as margin must stay in your account and can only be pledged through a margin pledge in the depository system.')])

CONTENT['details-of-client-bank-account'] = dict(
  intro=['Indiabulls Securities Limited (formerly Dhani Stocks Limited) can receive money from investors only in designated bank accounts called Upstreaming Client Nodal Bank Accounts (USCNBA). These accounts are also disclosed to the stock exchanges and shown on their websites under "Know/Locate your stock broker".',
         'Use only the accounts below to pay money into your trading account. The provision of exchange circular NSE/INSP/55402 dated 27 January 2023 stands modified to this extent with effect from 1 July 2023.'],
  bank=[('000705015235', 'ICICI Bank', 'ICIC0000007', ''), ('00030340011813', 'HDFC Bank', 'HDFC0000003', ''), ('007010200041131', 'Axis Bank', 'UTIB0000007', ''),
        ('05982340006475', 'HDFC Bank', 'HDFC0000598', ''), ('57500000466034', 'HDFC Bank', 'HDFC0000003', ''), ('00030340062928', 'HDFC Bank', 'HDFC0000003', ''),
        ('011102000066787', 'IDBI Bank', 'IBKL0000011', ''), ('2051943787', 'Kotak Mahindra Bank', 'KKBK0000261', ''), ('57500000472827', 'HDFC Bank', 'HDFC0000003', ''),
        ('10214958321', 'IDFC First', 'IDFB0020101', ''), ('919020077018619', 'Axis Bank', 'UTIB0001359', 'Bank account used for NRI clients')],
  faq=[('Which accounts can I pay money into?', 'Only the USCNBA accounts listed on this page. Each is named "Indiabulls Securities Ltd - USCNBA".'),
       ('Where else can I verify these accounts?', 'The stock exchanges display them on their websites under "Know/Locate your stock broker".'),
       ('Which account is for NRI clients?', 'Axis Bank account 919020077018619 (IFSC UTIB0001359) is used for NRI clients.')])

CONTENT['dos-and-donts-for-authorised-person-ap'] = dict(
  dos=['Trading terminals allotted to the AP are operated by an approved dealer only.',
       'Disclose all your bank accounts, whether held singly or jointly, to ISL during periodic inspection.',
       'Provide only administrative assistance to your clients.',
       'Have the infrastructure to discharge your duties as an AP: adequate office space, equipment and manpower.',
       'Display the notice board of ISL, with all details prescribed from time to time, at your location at all times.',
       'Display the SEBI registration certificate of ISL and the registration letter issued by the exchange on the notice board at all times.',
       'Display information about the investor grievance redressal mechanism prominently at all times.',
       'Make sure your mobile number and email address are not mapped to any of your clients in the UCC uploaded to the exchange.',
       'Keep the AP contact details (registered and communication address, email, mobile, any change of directors or partners) updated with ISL and with NSE, BSE and MCX at all times.',
       'Maintain a visitors register.', 'Maintain a client complaint register.'],
  donts=['Do not move funds or securities between you and your clients.',
         'Do not deal or associate with any other trading member or AP on behalf of your clients or yourself on the same stock exchange.',
         'Do not make fixed payments or transactions at regular intervals between you and your clients.',
         'Do not undertake cash dealings between you and your clients.',
         'Do not get involved in fund-based activities, collecting deposits from investors, unauthorised trading or any such scheme.',
         'Do not get involved in any illegal, dabba or paper trading.',
         'Do not deal with any unregistered intermediary on behalf of your clients or yourself.',
         'Do not accept deposits from the public or give assured returns to your clients.',
         "Do not place trades on behalf of ISL's clients.",
         'Do not generate client documents such as contract notes, statement of funds or daily margin statements and issue them directly to clients.',
         'Do not offer any incentive to clients for opening trading accounts.',
         'Do not issue advertisements to solicit business without the exchange\'s approval through ISL.',
         'Do not hold any of your trading or demat accounts with any broker or DP other than ISL.'],
  faq=[('Can an authorised person place trades for clients?', "No. An AP must not place trades on behalf of ISL's clients, and must provide only administrative assistance."),
       ('Can an authorised person move money between clients and themselves?', 'No. There must be no movement of funds and securities between the AP and clients, and no cash dealings.')])

CONTENT['investor-awareness-regarding-revised-guidelines-on-margin-collection'] = dict(
  sections=[('Attention investors', 'points', [
    ('Pledge is the only way to give securities as margin.', 'Stock brokers can accept securities as margin from clients only by way of pledge in the depository system with effect from 1 September 2020.'),
    ('Update your details.', 'Update your mobile number and email ID with your stock broker and depository participant. You then receive the OTP to create a pledge directly from the depository on your email ID or mobile number.'),
    ('Pay 20% upfront margin.', 'Pay 20% upfront margin of the transaction value to trade in the cash market segment.'),
    ('Read the exchange FAQs.', 'Refer to the exchange FAQs issued vide NSE circulars NSE/INSP/45191 dated 31 July 2020 and NSE/INSP/45534 dated 31 August 2020, BSE notices 20200731-7 dated 31 July 2020 and 20200831-45 dated 31 August 2020, and other guidelines issued from time to time.'),
    ('Check your holdings every month.', 'Check your securities, mutual funds and bonds in the consolidated account statement issued by NSDL or CDSL every month.')]) ],
  faq=[('From when can brokers accept securities only through pledge?', 'From 1 September 2020. Brokers can accept securities as margin from clients only by a pledge in the depository system.'),
       ('How much upfront margin do I pay in the cash market?', '20% of the transaction value.')])

CONTENT['risk-disclosures'] = dict(
  stats=[('9 in 10', 'Individual traders in equity futures and options made net losses'), ('₹50,000', 'Average net trading loss of loss makers (close to)'),
         ('28%', 'Of net losses spent again by loss makers as transaction costs'), ('15% to 50%', 'Share of profits that profit makers spent on transaction costs')],
  sections=[('What the study found', 'list', [
    '9 out of 10 individual traders in the equity futures and options segment incurred net losses.',
    'On average, loss makers registered a net trading loss close to ₹50,000.',
    'Over and above the net trading losses, loss makers spent an additional 28% of net trading losses as transaction costs.',
    'Those making net trading profits spent between 15% and 50% of such profits as transaction costs.']),
    ('Source', 'p', ['SEBI study dated 25 January 2023 on "Analysis of profit and loss of individual traders dealing in equity Futures and Options (F&O) segment". The aggregate findings are based on the annual profit or loss of individual traders in equity F&O during FY 2021-22.'])],
  faq=[('Where do these numbers come from?', 'From the SEBI study dated 25 January 2023 on the profit and loss of individual traders in equity F&O, covering FY 2021-22.'),
       ('Do profit makers pay costs too?', 'Yes. Those who made net profits spent between 15% and 50% of those profits as transaction costs.')])

CONTENT['segregation-and-monitoring-of-collateral-at-client-level'] = dict(
  intro=['SEBI circular SEBI/HO/MRD2_DCAP/CIR/2021/0598 dated 20 July 2021 put in place a framework for segregation and monitoring of collateral at client level. The circulars issued by the stock exchanges are listed below for reference.'],
  circ=[('NSE', ['NCL/CMPL/49348 dated 20 August 2021', 'NCL/CMPL/49640 dated 17 September 2021', 'NCL/CMPL/49764 dated 29 September 2021']),
        ('BSE', ['20210720-48 dated 20 July 2021', '20211109-52 dated 9 November 2021']),
        ('MCX', ['MCX/INSP/458/2021 dated 26 July 2021', 'MCX/MCXCCL/539/2021 dated 20 August 2021', 'MCX/MCXCCL/605/2021 dated 20 September 2021', 'MCX/MCXCCL/634/2021 dated 1 October 2021'])],
  links=[('Client collateral: segregation and allocation (ICCL)', 'https://www.icclindia.com/DynamicPages/UCCDetails.aspx')])

CONTENT['valid-upi-handles-for-fundtransfer'] = dict(
  intro=['As per the SEBI circular dated 11 June 2025, only "@valid" UPI handles are permitted for fund transfers to your trading account.'],
  upi='indiabulls.cf.brk@validicici',
  action='No action is required from your side. Continue your payment as usual through your UPI app.',
  faq=[('What is a valid UPI ID?', 'A verified payment address linked to a broker\'s bank account through authorised payment aggregators.'),
       ('Will my payment process change?', 'No. You continue to use your preferred UPI app. Only the backend UPI handle has been updated to comply with SEBI rules.'),
       ('Which UPI IDs should I trust?', 'Only use the UPI IDs shown on the Indiabulls Securities website and mobile app. Payments made to any other ID will not be recognised.'),
       ('What happens if I pay to the wrong UPI ID?', 'Such payments will not be credited to your trading account. Contact support immediately if this happens.'),
       ('Do I need to re-register anything?', 'No. The change is automatic through our payment partners on our platforms.')],
  circ='SEBI circular SEBI/HO/DEPA-II/DEPA-II_SRG/P/CIR/2025/86 dated 11 June 2025. Subject: adoption of standardised, validated and exclusive UPI IDs for payment collection by SEBI-registered intermediaries from investors.')

CONTENT['refund-and-cancellation'] = dict(
  intro=['Payments made through the payment gateway are non-refundable, except in the two cases below.'],
  sections=[('When we refund', 'points', [
    ('You were debited more than once.', "If your bank account is debited multiple times because of a technical error, or an excess amount is debited in one transaction because of a technical issue, the excess amount is refunded. Payment gateway charges are not refunded."),
    ('The payment failed but money was deducted.', 'If money is deducted from your bank account because of a technical error but the transaction is unsuccessful, a refund is issued. We refund only if the payment has been credited to our accounts. Otherwise your bank will refund or reverse the transaction.')]),
    ('How to ask for a refund', 'steps', [
      ('Send a request', 'Email the transaction number and the original payment receipt to helpdesk@dhani.com, as stated in the policy.'),
      ('We verify the payment', 'Indiabulls Securities Limited verifies the payment as per its standard procedure.'),
      ('Refund within 7 working days', 'If the payment is valid, the excess amount is refunded by electronic transfer within 7 working days of receiving your request.')])],
  faq=[('Are payment gateway payments refundable?', 'Not usually. They are refundable only if your account was debited more than once or in excess because of a technical error, or if money was deducted for a failed transaction and reached our accounts.'),
       ('How long does a refund take?', 'Within 7 working days of receiving your request, once the payment is verified.')])

CONTENT['procedure-for-filing-a-complaint-and-finding-out-status'] = dict(
  contacts=[('Email', 'grievances_isl@indiabulls.com', 'mailto:grievances_isl@indiabulls.com'), ('Email', 'helpdesk@indiabulls.com', 'mailto:helpdesk@indiabulls.com'), ('Helpline', '022-61446300', 'tel:02261446300')],
  sections=[('How a complaint is handled', 'steps', [
      ('Lodge your complaint', 'Use phone, email, a letter, or visit the office if you are not satisfied with the service or your query was not properly addressed.'),
      ('It is recorded', 'Every complaint, whichever way it arrives, is recorded in a dedicated database: the customer relationship management (CRM) software.'),
      ('You get a reference number', 'An automatic acknowledgement with a unique reference number (CRM reference ID or ticket number) is sent to you straight away.'),
      ('We reply', 'After analysing the complaint and gathering the data needed to find the facts, a response is sent to you.')]),
    ('Finding out the status', 'p', ['Contact Indiabulls Securities at the dedicated email IDs or the helpline whenever you want to know the status. Keep your unique reference number (CRM reference ID or ticket number) ready, because it is needed to look up the current status.'])],
  faq=[('Which email IDs and number can I use to complain?', 'grievances_isl@indiabulls.com and helpdesk@indiabulls.com, or the helpline 022-61446300.'),
       ('What do I need to check the status of my complaint?', 'The unique reference number (CRM reference ID or ticket number) you received when the complaint was recorded.'),
       ('What if I am not satisfied with the reply?', 'The investor charter explains how to escalate to the stock exchange, SEBI SCORES or the SMARTODR platform.')])

CONTENT['procedure-for-opening-an-account'] = dict(
  intro=['The online account opening platform is available on Android, iPhone and the web. Download the Indiabulls Securities: Stocks app from Google Play or the App Store, go to the sign-up page and enter the details to start onboarding. Web users can start from the onboarding link.'],
  sections=[('Step by step', 'steps', [
    ('Sign up', 'Tap the button to open a new account, then enter your mobile number and email ID.'),
    ('Verify your mobile number', 'A 6-digit OTP is sent to your mobile number. Enter it to verify the number.'),
    ('Verify your email ID', 'A 4-digit OTP is sent to your email ID. Enter it to verify the email.'),
    ('Verify your PAN', 'Enter your PAN and date of birth. The system checks the PAN with the income tax website, then fetches your details from the KRA database.'),
    ('Verify your bank account', 'Enter your bank account number and IFSC code, then pick your branch from the pop-up. The account is confirmed by a penny drop: Re. 1 is credited to it.'),
    ('Complete e-KYC', 'If you are not a KRA client, your details (PAN, Aadhaar and others) are fetched online through DigiLocker. If you are a KRA client, they are fetched from the KRA system. Either way you give consent by entering your Aadhaar details and an OTP. Income proof, photograph and signature are also fetched.'),
    ('Enter personal details', 'Marital status, annual income, occupation, tax residency, trading experience, father\'s name and similar. You also declare any regulatory action against you, whether you are or are related to a politically exposed person, any other country of tax residency, which depository (NSDL or CDSL) you want, and your consent for DP facilities.'),
    ('See brokerage and charges', 'The brokerage rates and other charges that apply to your account are shown.'),
    ('Upload documents', 'Upload a live selfie and your signature. For F&O, currency and commodity segments, upload income proof as well.'),
    ('Choose segments', 'Pick the segments you want to trade in.'),
    ('Accept the terms and choose MTF if you want it', 'Review your details and accept the terms. If you want the Margin Trading Facility, you also accept its terms and tariff sheet.'),
    ('Add a nominee, or opt out', 'To nominate, fill in the nominee details and upload the nominee\'s proof of identity. You can also add a nominee later in the app under Profile once the account is active, or submit a physical form with proof of identity.'),
    ('e-Sign', 'Review the details and documents in PDF form, then e-sign and verify them. Your journey is complete and the details go to the KYC team for verification.'),
    ('Account activation', 'After verification the account is activated. You receive a welcome email, the filled KYC form, the documents you signed, the nomination form, the DDPI form, the procedure and guidelines, and your login credentials by email.')])],
  faq=[('Can I open an account on my phone?', 'Yes. The online platform is available on Android, iPhone and the web.'),
       ('How is my bank account verified?', 'By a penny drop: Re. 1 is credited to the account you enter.'),
       ('Do I need to upload documents?', 'You upload a live selfie and signature. Other details are fetched through DigiLocker or the KRA system. For F&O, currency and commodity you also upload income proof.')])

CONTENT['investor-charter-stock-broker'] = dict(
  vision='To follow the highest standards of ethics and compliance while facilitating trading by clients in securities in a fair and transparent manner, so as to contribute to the creation of wealth for investors.',
  mission=['Provide high-quality and dependable service through innovation, capacity enhancement and use of technology.', 'Establish and maintain a relationship of trust and ethics with investors.', 'Observe the highest standards of compliance and transparency.', "Always keep protection of investors' interest as the goal while providing service.", 'Keep information shared by investors confidential, unless it must be provided to meet legal obligations or the investor has given specific consent.'],
  services=['Execution of trades on behalf of investors.', 'Issuance of contract notes.', 'Intimations about margin due payments.', 'Facilitating early pay-in obligation instructions.', "Periodic settlement of client's funds.", 'Retention statement of funds at the time of settlement.', 'Risk management systems to mitigate operational and market risk.', 'Client profile changes as instructed by the client.', 'Sharing information on circulars of Market Infrastructure Institutions (MII).', 'A copy of the Rights and Obligations document.', 'Communication of the Most Important Terms and Conditions (MITC).', "Redressal of investors' grievances."],
  rights=['Ask for and receive information about the work history and background of the person handling your account, and about the firm.', 'Receive complete information about the risks, obligations and costs of any investment before investing.', 'Receive a copy of all completed account forms and the Rights and Obligations document.', 'Receive a copy of the Most Important Terms and Conditions (MITC).', 'Receive account statements that are accurate and understandable.', 'Understand the terms and conditions of the transactions you undertake.', 'Access your funds in the prescribed manner and receive information on any restriction on access.', 'Receive complete information about maintenance or service charges, transaction or redemption fees and penalties, in a tariff sheet.', 'Discuss grievances with the compliance officer, compliance team or grievance redressal team and receive prompt and fair consideration.', 'Close zero-balance accounts online with minimal documentation.', 'Get copies of all policies, including the MITC, related to dealings in your account.', 'Not be discriminated against in services offered to equivalent clients.', 'Get only advertising material that follows the Code of Advertisement norms.', 'Be compensated from the Exchange Investor Protection Fund as per the norms if the broker defaults.', 'Trade in derivatives after submitting the relevant financial documents, subject to the broker\'s due diligence.', 'Get warnings on the trading system when placing orders in securities under surveillance measures.', 'Get access to products and services in a suitable manner even if differently abled.', 'Get access to educational materials of the MIIs and brokers.', 'Get access to all the exchanges of a segment you want to deal in, unless you opted out as per broker norms.', 'Deal with one or more stock brokers of your choice without any compulsion of minimum business.', 'Have access to the escalation matrix for communication with the broker.', 'Not be bound by any clause prescribed by brokers that contravenes regulatory provisions.'],
  timelines=[('KYC entered into the KRA system and CKYCR', '3 working days of account opening'), ('Client onboarding', 'Immediate, but not later than one week'), ('Order execution', 'Immediate on receipt of order, but not later than the same day'),
             ('Allocation of Unique Client Code', 'Before trading'), ('Copy of completed client registration documents to clients', '7 days from the date of upload of the Unique Client Code to the exchange by the trading member'),
             ('Issuance of contract notes', '24 hours of execution of trades'), ('Collection of upfront margin from client', 'Before initiation of trade'), ('Intimations about other margin due payments', 'At the end of the T day'),
             ('Settlement of client funds', 'First Friday or Saturday of the month or quarter as per the exchange pre-announced schedule'), ("Statement of accounts for funds, securities and commodities", 'Monthly'),
             ('Retention statement of funds or commodities', '5 days from the date of settlement'), ('Annual global statement', '30 days from the end of the financial year'), ('Investor grievance redressal', '21 calendar days from receipt of the complaint')],
  dos=['Read all documents and conditions before signing the account opening form.', 'Receive a copy of the KYC, the account opening documents and your Unique Client Code.', 'Read the product and operational framework and the timelines for trading, clearing and settlement.', 'Get all information about brokerage, fees and other charges.', 'Register your mobile number and email ID in your trading, demat and bank accounts to get regular alerts.', 'If a DDPI is executed, receive a copy. DDPI is not mandatory as per SEBI and the exchanges, so examine the scope of the powers before granting it.', 'Receive contract notes within 24 hours of execution, showing price, brokerage, GST and STT/CTT separately.', 'Receive funds and securities on time as prescribed by SEBI or the exchange.', 'Verify trades, contract notes and statements of account, and use the exchange trade verification facility. Approach the relevant authority for any discrepancy.', 'Receive statements of account periodically. With running account settlement, the broker must settle monthly or quarterly as you chose.', 'For grievances, approach the stock broker, the stock exchange or SEBI within the prescribed timelines.', 'Retain documents for trading activity. They help resolve disputes.'],
  donts=['Do not deal with an unregistered stock broker.', 'Do not forget to strike off blanks in your account opening and KYC forms.', 'Do not submit an incomplete account opening or KYC form.', 'Do not forget to report any change in information linked to your trading account and get confirmation of the update.', 'Do not transfer funds for trading to anyone other than a stock broker. No payment should be made in the name of an employee of the broker.', 'Do not ignore emails or SMS from the exchange about your trades. Raise a concern if you see a discrepancy.', 'Do not opt for digital contracts if you are not familiar with computers.', 'Do not share your trading password.', 'Do not fall for fixed or guaranteed return schemes.', 'Do not fall for fraudsters who send emails and SMS promising huge profits.', 'Do not follow the herd. Seek expert and professional advice for your investments.'],
  escalation=[('Stock broker', 'Write to the designated investor grievance email ID of the broker. The broker will try to resolve it immediately, and not later than 21 days from receiving it.'),
              ('Stock exchange', 'File on SCORES 2.0, the web-based centralised grievance redressal system of SEBI (scores.sebi.gov.in), or email the exchange\'s designated IDs. Two levels of review: the first by the designated body or exchange, the second by SEBI.'),
              ('Online dispute resolution', 'If you are not satisfied, file on the SMARTODR platform for online conciliation or arbitration.')],
  odr=[('Approach the market participant', 'Raise your complaint with the market participant first.'), ('Escalate', 'If you are not satisfied, escalate on SEBI SCORES or file on the SMARTODR portal.'), ('Review: 21 days', 'The relevant MII reviews the matter and tries to resolve it between the participant and you within 21 days.'),
       ('Conciliation: 21 days', 'If not resolved, the matter goes to conciliation. The conciliator tries for a settlement within 21 days, extendable by 10 days with the consent of the parties.'), ('Arbitration: 30 days', 'If conciliation fails, you can ask for arbitration. It is concluded within 30 days, extendable by 30 days with the consent of the parties.')],
  default=['A circular is issued announcing that the stock broker is declared a defaulter.', 'Information on the defaulter broker is published on the stock exchange website.', 'A public notice is issued inviting claims within a specified period.', 'Clients of the defaulter broker are informed by email and SMS so they can lodge claims in time.'],
  faq=[('Within how many days must a broker resolve my grievance?', 'Immediately, and not later than 21 calendar days from receiving it.'),
       ('When must I get my contract note?', 'Within 24 hours of the execution of your trades.'),
       ('Where can I complain if the broker does not resolve it?', 'On SEBI SCORES 2.0 or to the stock exchange, and then on the SMARTODR platform for conciliation or arbitration.')])

CONTENT['investor-charter-for-depository-depository-participants'] = dict(
  vision='To make the Indian securities market transparent, efficient and investor friendly by providing a safe, reliable, transparent and trusted record-keeping platform for investors to hold and transfer securities in dematerialised form.',
  mission=['Hold securities of investors in dematerialised form and facilitate their transfer, while ensuring safekeeping and protecting investors\' interest.', 'Give investors timely and accurate information about their holdings and transfers.', 'Provide the highest standards of investor education, awareness and timely service to strengthen investor protection and awareness of investor rights.'],
  about='A depository is an organisation that holds securities of investors in electronic form. Depositories serve exchanges, clearing corporations, depository participants (DPs), issuers and investors in primary and secondary markets. A depository carries out its activities through its agents, the depository participants.',
  timelines=[('Dematerialisation of securities', '7 days'), ('Rematerialisation of securities', '7 days'), ('Mutual fund conversion or de-statementisation', '5 days'), ('Re-conversion or re-statementisation of mutual fund units', '7 days'),
             ('Transmission of securities', '7 days'), ('Registering a pledge request', '15 days'), ('Closure of demat account', '2 days'),
             ('Settlement instruction (T+1)', 'Physical instructions up to 4 pm and electronic instructions up to 6 pm on T day for pay-in of securities'), ('Settlement instruction (T+0)', 'Early pay-in instructions up to 11:00 am on T day')],
  after='Timelines are for processing by the DP after receipt of proper documents. T means trade day.',
  services=['Value added services: Basic Services Demat Account (BSDA), transposition cum dematerialisation, linkages with the clearing system, and distribution of cash and non-cash corporate benefits (bonus, rights, IPOs and others), stock lending, demat of NSC and KVP, demat of warehouse receipts.', 'Consolidated account statement (CAS): issued 10 days from the end of the month if there were transactions in the previous month, or half-yearly if there were none.', 'Digital services: e-account opening, online instructions for execution, e-DIS or Demat Gateway, e-CAS and other services.'],
  escalation=[('Electronic', 'SCORES 2.0 (scores.sebi.gov.in) with a first review by the designated body and a second by SEBI; the depository portals (investor.nsdl.com for NSDL, cdslindia.com for CDSL); or email to relations@nsdl.com (NSDL) and complaints@cdslindia.com (CDSL).'),
              ('Offline', 'NSDL has a form to download. For CDSL, send a physical letter to its registered office. Complaints lodged directly with a depository are resolved within 21 days.'),
              ('Online dispute resolution', 'If you are not satisfied with the DP or other market participants, file on the SMARTODR platform for online conciliation or arbitration (smartodr.in).')],
  special='If a participant no longer meets the eligibility criteria, or surrenders its participation, you can transfer all your securities to any other participant of your choice without any charge, within 30 days of the intimation by letter or email.',
  faq=[('How long does dematerialisation take?', '7 days after the DP receives proper documents.'),
       ('How long does closing a demat account take?', '2 days after the DP receives proper documents.'),
       ('Where do I complain about my depository participant?', 'On SEBI SCORES 2.0, the depository portal, or by email to the depository. Complaints lodged directly with a depository are resolved within 21 days.')])

CONTENT['gtt-risk-management-policy-terms-of-use'] = dict(
  intro=['This policy sets out the process, risks and guidelines for GTT (Good Till Triggered) orders on the Indiabulls Securities platforms: how they are placed, executed and managed.'],
  facts=[('Validity', 'Up to 365 days, or until triggered'), ('Segments', 'NSE cash, BSE cash, NSE F&O, BSE F&O'), ('Order types', 'CNC and NRML only (no intraday MIS)'), ('Who can use it', 'Clients with POA or DDPI in favour of Indiabulls Securities')],
  overview='You place an order with a trigger price. It stays valid for up to 365 days from placement, or until it is triggered in the market, whichever comes first. When the trigger price is reached, your limit order is placed in the market automatically. The trigger price is valid only once: if it is hit but the limit order does not execute, you must enter the GTT order again. For F&O, a GTT order is valid for 365 days or until the contract expires, whichever is earlier. GTT is available only on the Indiabulls Securities DIY platforms, not through call-and-trade or branches.',
  defs=[('Trigger price', 'The price you set that activates the limit order. When the last traded price (LTP) meets or breaches it, your limit order is placed.'),
        ('Lower trigger price', 'If the scrip opens lower or breaches the trigger price on the downside (gap-down), the limit order is placed.'),
        ('Higher trigger price', 'If the scrip opens higher or breaches the trigger price on the upside (gap-up), the limit order is placed.'),
        ('Limit price', "The price at which the order is placed once the trigger is met. Limit price protection follows the exchange's policies."),
        ('LTP', 'Last traded price: the most recent trading price of a scrip, compared in real time with your trigger price.')],
  risks=[('Keep enough margin.', 'You need sufficient margin when you place a GTT order and for as long as it is active. If margin is short when the order triggers, it can be rejected.'),
         ('Keep enough holdings for sell orders.', 'For GTT CNC (delivery) sell orders you need enough holdings in your demat account, or the order is rejected on triggering.'),
         ('Execution is not guaranteed.', 'Once the limit order reaches the exchange, execution depends on the market price matching your limit price. If it is not executed by the end of the trading day, the exchange cancels it. Re-enter the GTT order to try again.'),
         ('Circuit limits and price range.', "Orders beyond the exchange's circuit limits are rejected. For derivatives, the exchange's limit price protection applies. An order outside the permissible range is cancelled by the exchange and you must replace the GTT order."),
         ('Corporate actions.', 'Splits, bonus issues, dividends and similar actions can affect your GTT order. You must monitor the impact. Indiabulls Securities is not responsible for order placement, execution or rejection due to corporate actions.'),
         ('Exchange and RMS rules apply.', 'Exchange rules on price ranges, margins and circuit limits apply, along with the RMS rules of Indiabulls Securities. GTT orders trigger on the LTP received from the exchange during active trading sessions.'),
         ('A triggered order lasts one day.', 'After it triggers, the order is valid only for that trading day.')],
  disclaimer='Indiabulls Securities Limited does not guarantee the execution of any order placed through GTT. Market conditions, execution delays or other factors can result in orders being partly filled, not filled at all, or cancelled.',
  faq=[('How long does a GTT order stay valid?', 'Up to 365 days from placement, or until it is triggered, whichever is first. For F&O, until the contract expires if that is earlier.'),
       ('Does GTT support intraday orders?', 'No. GTT supports only CNC (cash and carry) and NRML (normal) order types.'),
       ('What if my GTT order triggers but does not execute?', 'The exchange cancels it at the end of the trading day. You must enter the GTT order again.')])

CONTENT['stock-sip-terms-of-use'] = dict(
  intro=['This policy sets out the process, risks and guidelines for Stock SIP orders on the Indiabulls Securities platforms.'],
  overview='Stock SIP lets you automate investing in specific stocks. You instruct a regular purchase of a fixed amount, or a fixed number of shares, of a chosen stock over a period. For example, a Stock SIP for TCS that buys 10 shares every month for two years leaves you with 240 TCS shares at the end. You can customise the stock, quantity and frequency, or keep the SIP open-ended until you cancel it.',
  facts=[('Segments', 'NSE cash, BSE cash'), ('Order types', 'CNC and MKT only (no intraday MIS)'), ('Charges', 'Stock SIP is free, with no additional charges'), ('Stocks', 'All equity stocks, excluding ETFs')],
  timing=[('With Autopay', 'The order is placed at 10:00 am on the SIP due date. Keep enough funds in your trading balance before then.'), ('Without Autopay', 'Add funds to your trading balance yourself. The order is placed at 10:30 am on the SIP due date.')],
  points=['Corporate actions such as dividends, splits and category changes do not automatically change the schedules in the Stock SIP feature.',
          'If the SIP date falls on a trading holiday, the order runs on the next trading day. Example: a SIP due on the 10th, which is a Sunday, runs on Monday the 11th, and you are notified.',
          'Execution depends on the stock\'s liquidity on the due date. With too little liquidity, the order may not execute.',
          'If the order is not executed by the market close at 3:30 pm, the exchange cancels it. A cancelled order does not affect your active SIP plan or future SIP orders.',
          'For amount-based SIPs, the amount you enter includes brokerage and other charges. The amount actually invested is the total cost of the stocks bought, and the rest stays in your trading balance for later use or withdrawal.',
          'Prices vary between SIP creation and execution, so the number of shares bought can differ slightly for amount-based SIPs and from month to month.',
          'Stock SIP orders are executed between 10:00 am and 11:00 am on the scheduled date, to avoid the volatility of the first hours of trading.',
          'You receive contract notes and other communication in the usual way, physical or electronic, as you consented.',
          'If funds cannot be held or transferred because of a system failure or any other reason, the SIP transaction is not carried out.',
          'Indiabulls Securities does not have to inform you about SIP order generation and execution during corporate blackout days.',
          'The risk management and other internal policies that apply to your trades also apply to trades through this facility.',
          'Indiabulls Securities and its service providers are not liable for loss or delay caused by errors, failures, communication or system problems, or trading halts beyond their control.',
          'Indiabulls Securities may decide the timing for placing orders on the order placement day.'],
  defs=[('Stock SIP', 'Investing in stocks systematically by placing recurring orders at fixed intervals (daily, weekly or monthly). It averages the cost of purchases over time.'), ('SIP instalment date', 'The date on which the Stock SIP order is scheduled to run.'),
        ('Autopay', 'Automatically debits the required amount from the linked bank account or trading balance to fund the SIP order.'), ('Trading balance', 'The amount available in your trading account, used to fund Stock SIP orders. Too little balance can make an order fail.'),
        ('Mandate', 'Your authorisation to the broker or bank to deduct funds automatically for Stock SIP investments.'), ('SIP debit amount', 'The SIP amount you specify. It covers the SIP value plus taxes, charges and brokerage.'),
        ('Cancel', 'Stop or temporarily halt a Stock SIP at any time without penalties.')],
  disclaimer='Indiabulls Securities Limited does not guarantee the execution of any order placed through the Stock SIP feature. Market conditions, execution delays or other factors can result in orders being partly filled, not filled at all, or cancelled.',
  faq=[('Does Stock SIP cost anything?', 'No. The feature is free, with no additional charges. Normal brokerage and statutory charges on the purchases still apply as they do for any order.'),
       ('When does my SIP order run?', 'At 10:00 am on the due date with Autopay, or 10:30 am without Autopay. Orders run between 10:00 am and 11:00 am.'),
       ('What if my SIP date is a holiday?', 'The order runs on the next trading day and you are notified.'),
       ('Can I stop a Stock SIP?', 'Yes. You can cancel or temporarily halt a Stock SIP at any time without penalties.')])

CONTENT['frequently-asked-questions-faqs'] = dict(
  topics=[('Account opening and modification', ['How do I open a trading and demat account online?', 'How long does it take to activate my trading account?', 'What are the brokerage charges for investing in stocks and securities?', 'What are the annual maintenance charges on the demat account?', 'What is the User ID to log in to the trading platform?', 'Can I link multiple demat and bank accounts to my trading account?', 'What if my mobile number is not linked to my Aadhaar number?', 'How do I change or add a nominee?', 'What does KYC or KRA status mean, and how do I check it?', 'What is a Basic Services Demat Account (BSDA) and can an existing account be converted?', 'How do I change or update my email ID and mobile number online?']),
          ('Funds transfer', ['How can I add funds to my trading account?', 'When is a fund transfer from my linked bank account considered received?']),
          ('Trading and settlement', ['What types of orders are available?', 'What is a settlement cycle and a settlement holiday?', 'When does settlement happen in case of short delivery?', 'Why are purchased shares not visible in my holdings?']),
          ('Advice, transfers and closure', ['Does Indiabulls Securities provide stock investing tips or advice?', 'How do I transfer shares to another demat account?', 'How do I close my demat and trading account?']),
          ('Tender offers', ['Can I participate in tender offers through the app?']),
          ('Margin Trading Facility (MTF)', ['What is MTF pledge?', 'Who is eligible for MTF?', 'How do I activate or deactivate MTF?', 'How will I know MTF is activated or deactivated?', 'What is the turnaround time for activation or deactivation?']),
          ('Mutual funds', ['What is a mutual fund, a folio number and an asset management company?', 'What are the benefits of investing in mutual funds, and who should invest?', 'What influences mutual fund performance?', 'Is there a lock-in period for mutual fund units?', 'What is a SIP mandate?'])],
  faq=[('Where are the answers?', 'In the PDF linked on this page. This page lists the questions it covers so you can find the topic quickly.'),
       ('Can I open an account online?', 'Yes. The online platform is available on Android, iPhone and the web. The FAQ PDF notes that only individual accounts can be opened online, and your PAN should be linked to Aadhaar to finish onboarding in one go.'),
       ('Which accounts need offline opening?', 'HUF, joint, company, trust and LLP accounts are opened only offline, as stated in the FAQ PDF.')])

CONTENT['buy-back'] = dict(
  intro=['The Letter of Offer for the buy-back of fully paid-up equity shares of Indiabulls Ventures Limited, with the tender form. It was sent to registered equity shareholders as on the record date.'],
  facts=[('Company', 'Indiabulls Ventures Limited'), ('Record date', '19 December 2019'), ('Buy-back price', '₹150 per equity share, in cash'), ('Shares proposed', '6,66,66,666 equity shares'),
         ('Maximum size', 'Up to ₹1,000 crore, excluding transaction costs'), ('Method', 'Tender offer, under SEBI (Buy-back of Securities) Regulations, 2018'), ('Tendering period', '10 working days'), ('Designated stock exchange', 'BSE'),
         ('Manager to the buy-back', 'D & A Financial Services Private Limited'), ('Registrar', 'KFin Technologies Private Limited (formerly Karvy Fintech Private Limited)')],
  note='Figures are taken from the Letter of Offer (42 pages). The PDF is the official document and prevails. The announcements page lists the later closure notices.',
  faq=[('What was the buy-back price?', '₹150 per equity share, payable in cash, for up to ₹1,000 crore in total excluding transaction costs.'),
       ('How could shareholders tender shares?', 'Eligible shareholders placed orders in the acquisition window through their stock brokers during normal trading hours, for shares in demat form, during the 10-working-day tendering period.')])

CONTENT['member-detail'] = dict(
  entities=[('Stock broker', [('Name', 'Indiabulls Securities Limited (formerly Dhani Stocks Limited)'), ('SEBI registration', 'INZ000036136'), ('NSE membership', '08756 (capital market, futures and options, currency derivatives)'), ('BSE membership', '907 (capital market, futures and options)'), ('MCX membership', '12835')]),
            ('Depository participant', [('Name', 'Indiabulls Securities Limited (formerly Dhani Stocks Limited)'), ('SEBI registration', 'IN-DP-423-2019'), ('NSDL DP ID', 'IN302236'), ('CDSL DP ID', '12029900'), ('AMFI registration', 'ARN-160411 (distribution of mutual funds)')])],
  offices=[('Registered office', 'A-2, First Floor, Kirti Nagar, New Delhi 110015. Phone 011-41052775. Fax 011-42137986.'),
           ('Correspondence office', 'Plot no. 108, 5th Floor, IT Park, Udyog Vihar, Phase I, Gurugram 122016, Haryana. Phone 022-61446300.'),
           ('Email', 'helpdesk@indiabulls.com, grievances_isl@indiabulls.com')],
  kmp=[('Mr. Ashu Khanna', 'Whole time director', '0124-6685811', '9811321275', 'akhanna@indiabulls.com', 'isl_regulatory@indiabulls.com'),
       ('Mr. Rajkumar Gupta', 'Whole time director', '0124-6685860', '8368995033', 'rajkgupta@indiabulls.com', 'isl_regulatory@indiabulls.com'),
       ('Ms. Sangeeta Dahiya', 'Compliance officer (stock broking)', '022-61446310', '8368995035', 'sandahiya@indiabulls.com', 'complianceofficer@indiabulls.com'),
       ('Mr. Akshay Kumar Tiwary', 'Compliance officer (depository)', '022-61446320', '9654981072', 'aktiwary@indiabulls.com', 'complianceofficer_dp@indiabulls.com'),
       ('Mr. Sachin Bansal', 'Chief financial officer (CFO)', '022-61446310', '8572085677', 'sachin.b5@indiabulls.com', 'isl_regulatory@indiabulls.com')],
  faq=[('Who is the compliance officer for stock broking?', 'Ms. Sangeeta Dahiya, on 022-61446310 or complianceofficer@indiabulls.com, as listed in the key managerial personnel document.'),
       ('Who is the compliance officer for the depository?', 'Mr. Akshay Kumar Tiwary, on 022-61446320 or complianceofficer_dp@indiabulls.com.'),
       ('Where can I see the list of authorised persons?', 'In the "List of Authorised Persons (AP)" PDFs listed below.')])

CONTENT['policies-and-codes'] = dict(
  about=[('CSR policy', 'The Indiabulls group set up a public charitable trust, Indiabulls Foundation, in 2010 to support the poor and needy and to help the country develop. Following the Companies Act, 2013 (Section 135 and Schedule VII) and the CSR Rules in force from 1 April 2014, this policy sets out the corporate social responsibility approach.'),
         ('Whistle blower policy', 'Sets out how employees can report actual or potential violations of the code of conduct, legal or regulatory requirements, or misrepresentation of financial statements, without risk of victimisation, discrimination or disadvantage. The PDF is issued under the name of Dhani Services Limited (formerly Indiabulls Ventures Limited) and its group companies.')])

# complaint data transcribed from the PDF each page links to (month of November 2026)
COMPLAINTS = {
 'investor-complaint-data-stock-broker': dict(
   month='November 2026', entity='stock broker',
   cols=['Received from', 'Carried forward from previous month', 'Received during the month', 'Total pending', 'Resolved', 'Pending for less than 3 months', 'Pending for more than 3 months', 'Average resolution time (days)'],
   rows=[('Direct from investors', 0, 2, 2, 2, 0, 0, 1), ('SEBI (SCORES)', 3, 9, 12, 9, 3, 0, 6), ('Stock exchanges', 0, 0, 0, 0, 0, 0, 0), ('Other sources (if any)', 0, 0, 0, 0, 0, 0, 0)],
   total=('Grand total', 3, 11, 14, 11, 3, 0, None),
   monthly=[('Apr-26', 1, 28, 29, 0), ('May-26', 0, 6, 6, 0), ('Jun-26', 0, 15, 11, 4), ('Jul-26', 4, 11, 14, 1), ('Aug-26', 1, 8, 7, 2), ('Sep-26', 2, 13, 15, 0), ('Oct-26', 0, 7, 4, 3), ('Nov-26', 3, 11, 11, 3)],
   annual=[('2017-18', 3, 132, 126, 9), ('2018-19', 9, 126, 125, 10), ('2019-20', 10, 177, 175, 12), ('2020-21', 12, 126, 132, 6), ('2021-22', 6, 149, 152, 3), ('2022-23', 3, 79, 80, 2), ('2023-24', 2, 58, 57, 3), ('2024-25', 3, 112, 112, 3), ('2025-26', 3, 109, 111, 1)],
   annual_total=(1068, 1070), foot=[]),
 'investor-complaint-data-depository-participant': dict(
   month='November 2026', entity='depository participant',
   cols=['Received from', 'Carried forward from previous month', 'Received during the month', 'Total pending', 'Resolved', 'Pending for less than 3 months', 'Pending for more than 3 months', 'Average resolution time (days)'],
   rows=[('Directly from investors', 0, 1, 1, 1, 0, 0, 2), ('SEBI (SCORES)', 3, 7, 10, 9, 1, 0, 10), ('Depositories', 0, 3, 3, 1, 2, 0, 3), ('Other sources (if any)', 0, 0, 0, 0, 0, 0, 0)],
   total=('Grand total', 3, 11, 14, 11, 3, 0, None),
   monthly=[('Apr-26', 4, 7, 9, 2), ('May-26', 2, 6, 7, 1), ('Jun-26', 1, 7, 6, 2), ('Jul-26', 2, 6, 8, 0), ('Aug-26', 0, 7, 5, 2), ('Sep-26', 2, 7, 5, 4), ('Oct-26', 4, 5, 6, 3), ('Nov-26', 3, 11, 11, 3)],
   annual=[('2017-18', 0, 130, 130, 0), ('2018-19', 0, 81, 80, 1), ('2019-20', 1, 98, 98, 1), ('2020-21', 1, 109, 105, 5), ('2021-22', 5, 187, 187, 5), ('2022-23', 5, 139, 144, 0), ('2023-24', 0, 134, 123, 11), ('2024-25', 11, 143, 153, 1), ('2025-26', 1, 73, 70, 4)],
   annual_total=(1094, 1090),
   foot=['Resolved includes complaints of previous months resolved in the current month, if any.', 'Pending includes the total complaints pending as on the last day of the month, if any.',
         'Average resolution time is the total time taken to resolve each complaint in the month divided by the number of complaints resolved in the month.']),
}
