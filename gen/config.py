import os
import configparser


def get_configs():
    configs = configparser.ConfigParser()
    configs.read(os.path.join(os.path.expanduser('~'), '.gen', 'config'))
    return configs


def pretty_configs():
    configs = get_configs()
    fields = ('provider', 'model', 'effort')
    # the empty column at the beginning is for the default indicator
    rows = [('', 'Name', 'Provider', 'Model', 'Effort')]

    for profile_name, profile in configs.items():
        # TODO: use defaults properly so this isn't needed
        if profile_name == 'DEFAULT':
            continue

        rows.append((
            ' *' if profile_name == 'default' else '',
            profile_name,
            *(profile.get(field, '') for field in fields)
        ))

    widths = [max(lens) for lens in [map(len, data) for data in zip(*rows)]]

    ret = []
    for row in rows:
        row_ret = []
        for i, data in enumerate(row):
            row_ret.append(data.ljust(widths[i]))

        ret.append(' | '.join(row_ret))

    ret.insert(1, '-' * (len(widths) * 3 - 3 + sum(widths)))

    return '\n'.join(ret) + '\n'
